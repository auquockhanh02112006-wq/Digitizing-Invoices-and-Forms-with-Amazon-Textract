"""Unit tests for lambda/export_csv/app.py."""

import importlib.util
import json
import pathlib
from decimal import Decimal
from unittest.mock import MagicMock

APP_PATH = pathlib.Path(__file__).resolve().parents[1] / "lambda" / "export_csv" / "app.py"


def load_export_module():
    spec = importlib.util.spec_from_file_location("export_csv_app", APP_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_export_csv_enforces_kms_and_computes_quality_summary():
    mod = load_export_module()
    mod.BUCKET = "docdigitize-test-bucket"
    mod.KMS_KEY_ARN = "arn:aws:kms:us-east-1:123456789012:key/test-s3-cmk"
    mod.s3 = MagicMock()
    mod.table = MagicMock()

    # Simulate 2 paginated DynamoDB scan pages
    mod.table.scan.side_effect = [
        {
            "Items": [
                {
                    "doc_id": "aaa111",
                    "doc_type": "invoice",
                    "s3_key": "incoming/invoice/INV_001.jpg",
                    "status": "PROCESSED",
                    "avg_confidence": Decimal("97.50"),
                    "min_confidence": Decimal("94.10"),
                    "needs_review": False,
                    "review_reasons": [],
                    "fields": {"TOTAL": {"value": "$100.00", "confidence": Decimal("97.50")}},
                    "line_items": [{"ITEM": "Cloud", "PRICE": "100.00"}],
                    "processed_at": "2026-12-09T05:00:00+00:00",
                }
            ],
            "LastEvaluatedKey": {"doc_id": "aaa111"},
        },
        {
            "Items": [
                {
                    "doc_id": "bbb222",
                    "doc_type": "form",
                    "s3_key": "incoming/form/FRM_022.png",
                    "status": "NEEDS_REVIEW",
                    "avg_confidence": Decimal("79.20"),
                    "min_confidence": Decimal("68.00"),
                    "needs_review": True,
                    "review_reasons": ["Average confidence 79.20% < 90.0%"],
                    "fields": {"Full Name": {"value": "Jane Doe", "confidence": Decimal("79.20")}},
                    "line_items": [{"table_index": 0, "rows": [["Resource", "Qty"]]}],
                    "processed_at": "2026-12-09T05:01:00+00:00",
                }
            ]
        },
    ]

    result = mod.handler({}, None)

    assert result["total_documents"] == 2
    assert result["manual_review_count"] == 1
    assert result["manual_review_proportion_pct"] == 50.0
    assert result["by_doc_type"]["invoice"]["proportion_pct"] == 0.0
    assert result["by_doc_type"]["form"]["proportion_pct"] == 100.0

    # Verify all 4 S3 PutObject calls enforce SSE-KMS + exact CMK ARN
    assert mod.s3.put_object.call_count == 4
    uploaded = {}
    for call in mod.s3.put_object.call_args_list:
        kw = call.kwargs
        assert kw["Bucket"] == mod.BUCKET
        assert kw["ServerSideEncryption"] == "aws:kms"
        assert kw["SSEKMSKeyId"] == mod.KMS_KEY_ARN
        uploaded[kw["Key"].split("/")[-1]] = kw["Body"].decode("utf-8")

    assert set(uploaded.keys()) == {
        "documents.csv",
        "fields.csv",
        "line_items.csv",
        "quality_summary.json",
    }
    parsed_summary = json.loads(uploaded["quality_summary.json"])
    assert parsed_summary["manual_review_count"] == 1
