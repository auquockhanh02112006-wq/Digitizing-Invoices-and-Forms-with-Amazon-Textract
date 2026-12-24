"""Scaled Accuracy Evaluator: Per-Field Precision, Recall, F1 & Quality Gate Effectiveness.

Usage (Live AWS DynamoDB):
  python eval/evaluate.py --table Documents --gt eval/ground_truth --out eval/results/per_field_metrics.csv

Usage (Offline / Mock JSON test):
  python eval/evaluate.py --predictions-json path/to/preds.json --gt eval/ground_truth --out eval/results/per_field_metrics.csv
"""

import argparse
import csv
import glob
import json
import os
import re
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

import boto3

AMOUNT_KEYWORDS = ("total", "subtotal", "tax", "amount", "price", "budget")
DATE_KEYWORDS = ("date",)
DATE_FORMATS = (
    "%m/%d/%Y",
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m-%d-%Y",
    "%b %d, %Y",
    "%B %d, %Y",
)


def norm_key(k: str) -> str:
    return re.sub(r"[^a-z0-9]", "", k.lower())


def norm_val(field_name: str, raw_val: str) -> str:
    s = str(raw_val).strip()
    fl = field_name.lower()

    if any(k in fl for k in AMOUNT_KEYWORDS):
        cleaned = s.replace(",", "")
        m = re.search(r"-?\d+(?:\.\d+)?", cleaned)
        if m:
            try:
                return f"{Decimal(m.group(0)):.2f}"
            except InvalidOperation:
                pass

    if any(k in fl for k in DATE_KEYWORDS):
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue

    return re.sub(r"[^a-z0-9]", "", s.lower())


def load_ddb_predictions(table_name: str, region: str = "us-east-1") -> dict:
    tbl = boto3.resource("dynamodb", region_name=region).Table(table_name)
    items, kwargs = [], {}
    while True:
        resp = tbl.scan(**kwargs)
        items.extend(resp.get("Items", []))
        if "LastEvaluatedKey" not in resp:
            break
        kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]
    return {os.path.basename(i["s3_key"]): i for i in items if "s3_key" in i}


def load_json_predictions(json_path: str) -> dict:
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {os.path.basename(i["s3_key"]): i for i in data if "s3_key" in i}
    return data


def evaluate_predictions(gt_records: list[dict], preds: dict):
    stats = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    gate_matrix = {
        "error_and_flagged": 0,
        "error_not_flagged": 0,
        "clean_and_flagged": 0,
        "clean_not_flagged": 0,
    }

    for gt in gt_records:
        item = preds.get(gt["file"], {})
        pred_fields = {
            norm_key(k): v.get("value", "")
            for k, v in item.get("fields", {}).items()
        }
        flagged = bool(item.get("needs_review", True))
        doc_had_error = False

        for field, truth in gt["fields"].items():
            st = stats[(gt["doc_type"], field)]
            got = pred_fields.get(norm_key(field))
            if got is None or str(got).strip() == "":
                st["fn"] += 1
                doc_had_error = True
            elif norm_val(field, got) == norm_val(field, truth):
                st["tp"] += 1
            else:
                st["fp"] += 1
                st["fn"] += 1
                doc_had_error = True

        if doc_had_error and flagged:
            gate_matrix["error_and_flagged"] += 1
        elif doc_had_error and not flagged:
            gate_matrix["error_not_flagged"] += 1
        elif not doc_had_error and flagged:
            gate_matrix["clean_and_flagged"] += 1
        else:
            gate_matrix["clean_not_flagged"] += 1

    rows = []
    p_list, r_list, f1_list = [], [], []
    for (dtype, field), s in sorted(stats.items()):
        tp, fp, fn = s["tp"], s["fp"], s["fn"]
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
        p_list.append(p)
        r_list.append(r)
        f1_list.append(f1)
        rows.append(
            {
                "doc_type": dtype,
                "field": field,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": round(p, 4),
                "recall": round(r, 4),
                "f1": round(f1, 4),
            }
        )

    macro = {
        "precision": round(sum(p_list) / len(p_list), 4) if p_list else 0.0,
        "recall": round(sum(r_list) / len(r_list), 4) if r_list else 0.0,
        "f1": round(sum(f1_list) / len(f1_list), 4) if f1_list else 0.0,
    }
    total_err_docs = (
        gate_matrix["error_and_flagged"] + gate_matrix["error_not_flagged"]
    )
    catch_rate = (
        round(100.0 * gate_matrix["error_and_flagged"] / total_err_docs, 2)
        if total_err_docs
        else 100.0
    )

    return rows, macro, gate_matrix, catch_rate


def collect_error_cases(gt_records: list[dict], preds: dict) -> list[dict]:
    """Collect per-document field-level OCR mismatches/omissions for root-cause error analysis."""
    cases = []
    for gt in gt_records:
        item = preds.get(gt["file"], {})
        pred_fields = {
            norm_key(k): v.get("value", "")
            for k, v in item.get("fields", {}).items()
        }
        flagged = bool(item.get("needs_review", True))
        mismatches = []
        for field, truth in gt["fields"].items():
            got = pred_fields.get(norm_key(field))
            if got is None or str(got).strip() == "":
                mismatches.append(
                    {
                        "field": field,
                        "error_type": "MISSING",
                        "expected": str(truth),
                        "predicted": "",
                    }
                )
            elif norm_val(field, got) != norm_val(field, truth):
                mismatches.append(
                    {
                        "field": field,
                        "error_type": "MISMATCH",
                        "expected": str(truth),
                        "predicted": str(got),
                    }
                )
        if mismatches:
            cases.append(
                {
                    "file": gt["file"],
                    "doc_type": gt["doc_type"],
                    "heavy_noise": bool(gt.get("heavy_noise", False)),
                    "needs_review": flagged,
                    "caught_by_quality_gate": flagged,
                    "avg_confidence": float(item.get("avg_confidence", 0.0)),
                    "min_confidence": float(item.get("min_confidence", 0.0)),
                    "review_reasons": list(item.get("review_reasons", [])),
                    "mismatches": mismatches,
                }
            )
    return cases


def main():
    ap = argparse.ArgumentParser(description="Evaluate Textract per-field accuracy.")
    ap.add_argument("--table", default="Documents", help="DynamoDB table name")
    ap.add_argument("--region", default=os.environ.get("AWS_REGION", "us-east-1"))
    ap.add_argument(
        "--predictions-json",
        default=None,
        help="Optional offline predictions JSON file (bypasses DynamoDB scan)",
    )
    ap.add_argument("--gt", default="eval/ground_truth", help="Ground truth directory")
    ap.add_argument(
        "--out",
        default="eval/results/per_field_metrics.csv",
        help="Output CSV metrics path",
    )
    args = ap.parse_args()

    preds = (
        load_json_predictions(args.predictions_json)
        if args.predictions_json
        else load_ddb_predictions(args.table, region=args.region)
    )

    gt_files = sorted(glob.glob(os.path.join(args.gt, "*.json")))
    gt_records = []
    for path in gt_files:
        with open(path, encoding="utf-8") as f:
            gt_records.append(json.load(f))

    rows, macro, gate_matrix, catch_rate = evaluate_predictions(gt_records, preds)
    error_cases = collect_error_cases(gt_records, preds)

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["doc_type", "field", "tp", "fp", "fn", "precision", "recall", "f1"]
        )
        for row in rows:
            writer.writerow(
                [
                    row["doc_type"],
                    row["field"],
                    row["tp"],
                    row["fp"],
                    row["fn"],
                    f"{row['precision']:.4f}",
                    f"{row['recall']:.4f}",
                    f"{row['f1']:.4f}",
                ]
            )
        if rows:
            writer.writerow(
                [
                    "MACRO_AVG",
                    "ALL_FIELDS",
                    "-",
                    "-",
                    "-",
                    f"{macro['precision']:.4f}",
                    f"{macro['recall']:.4f}",
                    f"{macro['f1']:.4f}",
                ]
            )

    summary_path = os.path.join(out_dir or ".", "evaluation_summary.json")
    summary = {
        "total_documents_evaluated": len(gt_records),
        "macro_avg": macro,
        "quality_gate_matrix": gate_matrix,
        "quality_gate_error_catch_rate_pct": catch_rate,
        "error_document_count": len(error_cases),
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    errors_path = os.path.join(out_dir or ".", "error_cases.json")
    with open(errors_path, "w", encoding="utf-8") as f:
        json.dump(error_cases, f, indent=2)

    print(f"Evaluated {len(gt_records)} documents -> saved {args.out}")
    print(f"Saved {len(error_cases)} error case(s) -> {errors_path}")
    print(
        f"Macro Avg -> Precision: {macro['precision']:.4f} | Recall: {macro['recall']:.4f} | F1: {macro['f1']:.4f}"
    )
    print(f"Quality Gate Error Catch Rate: {catch_rate:.2f}%")
    print("Quality Gate Matrix:", json.dumps(gate_matrix, indent=2))


if __name__ == "__main__":
    main()
