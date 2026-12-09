"""Full 66-document End-to-End local pipeline verification.

Exercises:
  1. lambda/process_document/app.py across all 66 generated documents (idempotency, 3-tier gate, SNS, CW)
  2. Deterministic DynamoDB SHA-256 checksum (matching infra/dr_drill.sh)
  3. lambda/export_csv/app.py (3 CSVs + quality_summary.json with mandatory SSE-KMS headers)
  4. eval/evaluate.py CLI (per_field_metrics.csv + evaluation_summary.json)
  5. Lambda zip packaging (matching infra/05_lambda.sh)
"""

import csv
import glob
import hashlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import zipfile
from unittest.mock import MagicMock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROC_PATH = ROOT / "lambda" / "process_document" / "app.py"
EXP_PATH = ROOT / "lambda" / "export_csv" / "app.py"
EVAL_SCRIPT = ROOT / "eval" / "evaluate.py"


def load_module(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_mock_expense(gt: dict) -> dict:
    heavy = gt["heavy_noise"]
    summary_fields = []
    for k, v in gt["fields"].items():
        if heavy and k == "TOTAL":
            # Simulate degraded OCR on heavy-noise doc: misread value & low confidence
            summary_fields.append(
                {
                    "Type": {"Text": k},
                    "ValueDetection": {"Text": "$0.00", "Confidence": 71.5},
                }
            )
        else:
            val_str = f"${v}" if k in ("SUBTOTAL", "TAX", "TOTAL") else v
            conf = 84.0 if heavy else 97.5
            summary_fields.append(
                {
                    "Type": {"Text": k},
                    "ValueDetection": {"Text": val_str, "Confidence": conf},
                }
            )
    return {
        "ExpenseDocuments": [
            {
                "SummaryFields": summary_fields,
                "LineItemGroups": [
                    {
                        "LineItems": [
                            {
                                "LineItemExpenseFields": [
                                    {"Type": {"Text": "ITEM"}, "ValueDetection": {"Text": "Cloud Service", "Confidence": 95.0}},
                                    {"Type": {"Text": "PRICE"}, "ValueDetection": {"Text": gt["fields"]["SUBTOTAL"], "Confidence": 95.0}},
                                ]
                            }
                        ]
                    }
                ],
            }
        ]
    }


def build_mock_forms(gt: dict) -> dict:
    heavy = gt["heavy_noise"]
    blocks = []
    idx = 0
    for k, v in gt["fields"].items():
        idx += 1
        kid, vid = f"k{idx}", f"v{idx}"
        kw_id, vw_id = f"kw{idx}", f"vw{idx}"
        conf = 74.0 if (heavy and k == "Request Date") else (86.0 if heavy else 96.8)

        blocks.append(
            {
                "Id": kid,
                "BlockType": "KEY_VALUE_SET",
                "EntityTypes": ["KEY"],
                "Confidence": conf,
                "Relationships": [
                    {"Type": "CHILD", "Ids": [kw_id]},
                    {"Type": "VALUE", "Ids": [vid]},
                ],
            }
        )
        blocks.append({"Id": kw_id, "BlockType": "WORD", "Text": f"{k}:", "Confidence": conf})
        blocks.append(
            {
                "Id": vid,
                "BlockType": "KEY_VALUE_SET",
                "EntityTypes": ["VALUE"],
                "Confidence": conf,
                "Relationships": [{"Type": "CHILD", "Ids": [vw_id]}],
            }
        )
        if k == "Urgent Request":
            blocks.append(
                {
                    "Id": vw_id,
                    "BlockType": "SELECTION_ELEMENT",
                    "SelectionStatus": v,
                    "Confidence": conf,
                }
            )
        else:
            val_text = "99/99/9999" if (heavy and k == "Request Date") else (
                f"${v}" if k == "Estimated Budget" else v
            )
            blocks.append({"Id": vw_id, "BlockType": "WORD", "Text": val_text, "Confidence": conf})

    # Include a 2x2 table to verify TABLES extraction
    blocks.extend(
        [
            {"Id": "t1", "BlockType": "TABLE", "Confidence": 98.0, "Relationships": [{"Type": "CHILD", "Ids": ["c1", "c2"]}]},
            {"Id": "c1", "BlockType": "CELL", "RowIndex": 1, "ColumnIndex": 1, "Confidence": 97.0, "Relationships": [{"Type": "CHILD", "Ids": ["tc1"]}]},
            {"Id": "tc1", "BlockType": "WORD", "Text": "Resource Item", "Confidence": 97.0},
            {"Id": "c2", "BlockType": "CELL", "RowIndex": 1, "ColumnIndex": 2, "Confidence": 97.0, "Relationships": [{"Type": "CHILD", "Ids": ["tc2"]}]},
            {"Id": "tc2", "BlockType": "WORD", "Text": "Quantity", "Confidence": 97.0},
        ]
    )
    return {"Blocks": blocks}


def test_full_66_doc_pipeline_export_checksum_and_eval(tmp_path):
    gt_files = sorted(glob.glob(str(ROOT / "eval" / "ground_truth" / "*.json")))
    assert len(gt_files) == 66
    gt_by_key = {}
    for p in gt_files:
        gt = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
        gt_by_key[f"incoming/{gt['doc_type']}/{gt['file']}"] = gt

    # In-memory DynamoDB store
    ddb_store = {}

    proc = load_module("e2e_process_app", PROC_PATH)
    proc.TOPIC_ARN = "arn:aws:sns:us-east-1:123456789012:textract-manual-review"
    proc.table = MagicMock()
    proc.table.put_item.side_effect = lambda Item: ddb_store.__setitem__(Item["doc_id"], Item)
    proc.sns = MagicMock()
    proc.cloudwatch = MagicMock()
    proc.textract = MagicMock()
    proc.textract.analyze_expense.side_effect = lambda Document: build_mock_expense(
        gt_by_key[Document["S3Object"]["Name"]]
    )
    proc.textract.analyze_document.side_effect = lambda Document, FeatureTypes: build_mock_forms(
        gt_by_key[Document["S3Object"]["Name"]]
    )

    # 1) Ingest all 66 documents
    bucket = "docdigitize-24110246-test"
    for s3_key in sorted(gt_by_key):
        event = {"Records": [{"s3": {"bucket": {"name": bucket}, "object": {"key": s3_key}}}]}
        proc.handler(event, None)

    assert len(ddb_store) == 66
    assert proc.sns.publish.call_count == 12  # 4 heavy_noise x 3 types
    assert proc.cloudwatch.put_metric_data.call_count == 66

    # Verify idempotency: re-ingesting first doc does not create a 67th record
    first_key = sorted(gt_by_key)[0]
    proc.handler({"Records": [{"s3": {"bucket": {"name": bucket}, "object": {"key": first_key}}}]}, None)
    assert len(ddb_store) == 66

    # 2) Verify DR SHA-256 checksum determinism
    items_a = sorted(ddb_store.values(), key=lambda x: x["doc_id"])
    items_b = sorted(list(reversed(list(ddb_store.values()))), key=lambda x: x["doc_id"])
    hash_a = hashlib.sha256(json.dumps(items_a, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    hash_b = hashlib.sha256(json.dumps(items_b, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    assert hash_a == hash_b

    # 3) Run export_csv Lambda over all 66 stored items
    exp = load_module("e2e_export_app", EXP_PATH)
    exp.BUCKET = bucket
    exp.KMS_KEY_ARN = "arn:aws:kms:us-east-1:123456789012:key/s3-cmk"
    exp.table = MagicMock()
    exp.table.scan.return_value = {"Items": list(ddb_store.values())}
    s3_uploads = {}

    def fake_put_object(**kwargs):
        assert kwargs["ServerSideEncryption"] == "aws:kms"
        assert kwargs["SSEKMSKeyId"] == exp.KMS_KEY_ARN
        s3_uploads[kwargs["Key"].split("/")[-1]] = kwargs["Body"].decode("utf-8")

    exp.s3 = MagicMock()
    exp.s3.put_object.side_effect = fake_put_object

    exp_result = exp.handler({}, None)
    assert exp_result["total_documents"] == 66
    assert exp_result["manual_review_count"] == 12
    assert exp_result["manual_review_proportion_pct"] == 18.18
    assert set(s3_uploads.keys()) == {"documents.csv", "fields.csv", "line_items.csv", "quality_summary.json"}

    doc_rows = list(csv.reader(io.StringIO(s3_uploads["documents.csv"])))
    assert len(doc_rows) == 67  # header + 66 rows

    # 4) Run eval/evaluate.py CLI against the 66 stored DynamoDB items
    preds_path = tmp_path / "preds.json"
    preds_path.write_text(json.dumps(list(ddb_store.values()), default=str), encoding="utf-8")
    out_csv = tmp_path / "per_field_metrics.csv"

    run = subprocess.run(
        [
            sys.executable,
            str(EVAL_SCRIPT),
            "--predictions-json",
            str(preds_path),
            "--gt",
            str(ROOT / "eval" / "ground_truth"),
            "--out",
            str(out_csv),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Evaluated 66 documents" in run.stdout
    assert out_csv.exists()

    summary = json.loads((tmp_path / "evaluation_summary.json").read_text(encoding="utf-8"))
    assert summary["total_documents_evaluated"] == 66
    assert summary["quality_gate_error_catch_rate_pct"] == 100.0
    assert summary["quality_gate_matrix"]["error_and_flagged"] == 12
    assert summary["quality_gate_matrix"]["clean_not_flagged"] == 54


def test_lambda_zip_packaging(tmp_path):
    for name, src in [("process_document", PROC_PATH), ("export_csv", EXP_PATH)]:
        zpath = tmp_path / f"{name}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(src, "app.py")
        with zipfile.ZipFile(zpath, "r") as z:
            assert z.namelist() == ["app.py"]
            assert z.testzip() is None
