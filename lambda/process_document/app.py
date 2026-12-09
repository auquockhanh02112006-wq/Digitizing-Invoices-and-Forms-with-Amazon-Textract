"""AWS Lambda: Core Textract Pipeline + 3-Tier Quality Gate + SNS Alert + CloudWatch Metrics."""

import hashlib
import json
import logging
import os
import time
import urllib.parse
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.config import Config

logger = logging.getLogger()
logger.setLevel(logging.INFO)

AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
TEXTRACT_CONFIG = Config(retries={"max_attempts": 5, "mode": "adaptive"})

textract = boto3.client("textract", region_name=AWS_REGION, config=TEXTRACT_CONFIG)
sns = boto3.client("sns", region_name=AWS_REGION)
cloudwatch = boto3.client("cloudwatch", region_name=AWS_REGION)
table = boto3.resource("dynamodb", region_name=AWS_REGION).Table(
    os.environ.get("TABLE_NAME", "Documents")
)

TOPIC_ARN = os.environ.get("ALERT_TOPIC_ARN", "")
AVG_THRESHOLD = float(os.environ.get("AVG_CONF_THRESHOLD", "90.0"))
FIELD_THRESHOLD = float(os.environ.get("FIELD_CONF_THRESHOLD", "82.0"))
RETENTION_DAYS = int(os.environ.get("RETENTION_DAYS", "90"))
NAMESPACE = "DocDigitize"

# Required fields per document type (normalized lowercase alphanumeric keys)
REQUIRED_FIELDS = {
    "invoice": ["vendorname", "invoicereceiptid", "invoicereceiptdate", "total"],
    "receipt": ["vendorname", "invoicereceiptid", "invoicereceiptdate", "total"],
    "form": ["fullname", "applicantid", "department", "requestdate"],
}


def norm_key(k: str) -> str:
    return "".join(ch for ch in k.lower() if ch.isalnum())


def to_dec(x: float) -> Decimal:
    return Decimal(str(round(float(x), 2)))


def compute_doc_id(bucket: str, key: str) -> str:
    return hashlib.sha256(f"{bucket}/{key}".encode("utf-8")).hexdigest()[:16]


def evaluate_quality_gate(doc_type: str, raw_fields: dict, all_confs: list[float]):
    """3-Tier Quality Gate: required fields, average confidence, and per-field confidence."""
    avg_conf = sum(all_confs) / len(all_confs) if all_confs else 0.0
    min_conf = min(all_confs) if all_confs else 0.0
    low_fields = [
        name for name, meta in raw_fields.items() if meta["confidence"] < FIELD_THRESHOLD
    ]

    present_norm_keys = {
        norm_key(k) for k, v in raw_fields.items() if str(v.get("value", "")).strip()
    }
    missing_req = [
        req for req in REQUIRED_FIELDS.get(doc_type, []) if req not in present_norm_keys
    ]

    reasons = []
    if not raw_fields:
        reasons.append("No key-value fields extracted")
    if missing_req:
        reasons.append(f"Missing required fields: {', '.join(missing_req)}")
    if avg_conf < AVG_THRESHOLD:
        reasons.append(f"Average confidence {avg_conf:.2f}% < {AVG_THRESHOLD:.1f}%")
    if low_fields:
        reasons.append(f"Fields below {FIELD_THRESHOLD:.1f}%: {', '.join(low_fields)}")

    needs_review = bool(reasons)
    return avg_conf, min_conf, low_fields, missing_req, reasons, needs_review


def handler(event, context):
    processed = []
    for rec in event.get("Records", []):
        bucket = rec["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(rec["s3"]["object"]["key"])
        if not key.startswith("incoming/"):
            logger.info("Skipping non-incoming S3 key: %s", key)
            continue
        result = process_single_document(bucket, key)
        processed.append(result)
    return {"processed_count": len(processed), "documents": processed}


def process_single_document(bucket: str, key: str):
    parts = key.split("/")  # incoming/<doc_type>/<filename>
    doc_type = parts[1].lower() if len(parts) > 2 else "unknown"
    doc_id = compute_doc_id(bucket, key)
    now = datetime.now(timezone.utc).isoformat()
    s3_doc = {"S3Object": {"Bucket": bucket, "Name": key}}

    try:
        if doc_type in ("invoice", "receipt"):
            api = "AnalyzeExpense"
            raw_fields, items, all_confs = parse_expense(
                textract.analyze_expense(Document=s3_doc)
            )
        else:
            api = "AnalyzeDocument"
            resp = textract.analyze_document(
                Document=s3_doc, FeatureTypes=["FORMS", "TABLES"]
            )
            raw_fields, items, all_confs = parse_forms(resp)
    except Exception as exc:
        logger.exception("Textract processing failed for s3://%s/%s", bucket, key)
        table.put_item(
            Item={
                "doc_id": doc_id,
                "s3_key": key,
                "doc_type": doc_type,
                "status": "FAILED",
                "needs_review": True,
                "error": str(exc)[:500],
                "processed_at": now,
                "expires_at": int(time.time()) + RETENTION_DAYS * 86400,
            }
        )
        emit_metrics(doc_type, failed=True)
        raise

    avg_conf, min_conf, low_fields, missing_req, reasons, needs_review = (
        evaluate_quality_gate(doc_type, raw_fields, all_confs)
    )

    ddb_fields = {
        k: {"value": v["value"], "confidence": to_dec(v["confidence"])}
        for k, v in raw_fields.items()
    }
    status = "NEEDS_REVIEW" if needs_review else "PROCESSED"

    table.put_item(
        Item={
            "doc_id": doc_id,
            "s3_key": key,
            "doc_type": doc_type,
            "textract_api": api,
            "status": status,
            "needs_review": needs_review,
            "avg_confidence": to_dec(avg_conf),
            "min_confidence": to_dec(min_conf),
            "low_conf_fields": low_fields,
            "missing_required_fields": missing_req,
            "review_reasons": reasons,
            "fields": ddb_fields,
            "line_items": items,
            "processed_at": now,
            "expires_at": int(time.time()) + RETENTION_DAYS * 86400,
        }
    )

    if needs_review and TOPIC_ARN:
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"[DocDigitize] Manual Review Required: {os.path.basename(key)}"[:100],
            Message=json.dumps(
                {
                    "doc_id": doc_id,
                    "s3_uri": f"s3://{bucket}/{key}",
                    "doc_type": doc_type,
                    "avg_confidence": round(avg_conf, 2),
                    "min_confidence": round(min_conf, 2),
                    "reasons": reasons,
                },
                indent=2,
            ),
        )

    emit_metrics(doc_type, needs_review=needs_review, avg_conf=avg_conf)
    logger.info(
        json.dumps(
            {
                "event": "document_processed",
                "doc_id": doc_id,
                "s3_key": key,
                "doc_type": doc_type,
                "api": api,
                "status": status,
                "avg_confidence": round(avg_conf, 2),
                "min_confidence": round(min_conf, 2),
                "needs_review": needs_review,
            }
        )
    )
    return {
        "doc_id": doc_id,
        "status": status,
        "needs_review": needs_review,
        "avg_confidence": round(avg_conf, 2),
    }


def emit_metrics(
    doc_type: str,
    needs_review: bool = False,
    failed: bool = False,
    avg_conf: float | None = None,
):
    dims = [{"Name": "DocType", "Value": doc_type}]
    metric_data = [
        {"MetricName": "DocumentsProcessed", "Value": 1, "Unit": "Count"},
        {
            "MetricName": "DocumentsNeedsReview",
            "Value": 1 if needs_review else 0,
            "Unit": "Count",
        },
        {
            "MetricName": "DocumentsFailed",
            "Value": 1 if failed else 0,
            "Unit": "Count",
        },
    ]
    if avg_conf is not None:
        metric_data.append(
            {
                "MetricName": "AvgConfidence",
                "Value": round(avg_conf, 2),
                "Unit": "Percent",
                "Dimensions": dims,
            }
        )
    cloudwatch.put_metric_data(Namespace=NAMESPACE, MetricData=metric_data)


def parse_expense(resp: dict):
    fields, items, confs = {}, [], []
    for doc in resp.get("ExpenseDocuments", []):
        for f in doc.get("SummaryFields", []):
            ftype = f.get("Type", {}).get("Text")
            val = f.get("ValueDetection", {})
            text = (val.get("Text") or "").strip()
            if not ftype or ftype == "OTHER" or not text:
                continue
            conf = float(val.get("Confidence", 0.0))
            if ftype in fields and fields[ftype]["confidence"] >= conf:
                continue
            fields[ftype] = {"value": text, "confidence": conf}

        for group in doc.get("LineItemGroups", []):
            for li in group.get("LineItems", []):
                row = {}
                for exp_field in li.get("LineItemExpenseFields", []):
                    ename = exp_field.get("Type", {}).get("Text")
                    eval_det = exp_field.get("ValueDetection", {})
                    etext = (eval_det.get("Text") or "").strip()
                    if ename and ename != "OTHER" and etext:
                        row[ename] = etext
                        confs.append(float(eval_det.get("Confidence", 0.0)))
                if row:
                    items.append(row)

    confs.extend(meta["confidence"] for meta in fields.values())
    return fields, items, confs


def extract_block_text_and_conf(block: dict, blocks_by_id: dict):
    tokens, child_confs = [], []
    for rel in block.get("Relationships", []):
        if rel.get("Type") == "CHILD":
            for cid in rel.get("Ids", []):
                child = blocks_by_id.get(cid)
                if not child:
                    continue
                btype = child.get("BlockType")
                if btype == "WORD":
                    tokens.append(child.get("Text", ""))
                    child_confs.append(float(child.get("Confidence", 0.0)))
                elif btype == "SELECTION_ELEMENT":
                    tokens.append(child.get("SelectionStatus", "NOT_SELECTED"))
                    child_confs.append(float(child.get("Confidence", 0.0)))
    conf = min(child_confs) if child_confs else float(block.get("Confidence", 0.0))
    return " ".join(tokens).strip(), conf


def parse_forms(resp: dict):
    blocks = {b["Id"]: b for b in resp.get("Blocks", [])}
    fields, tables, confs = {}, [], []

    for b in blocks.values():
        if b.get("BlockType") == "KEY_VALUE_SET" and "KEY" in b.get("EntityTypes", []):
            key_text, key_conf = extract_block_text_and_conf(b, blocks)
            key_text = key_text.rstrip(":").strip()
            val_block = next(
                (
                    blocks[vid]
                    for rel in b.get("Relationships", [])
                    if rel.get("Type") == "VALUE"
                    for vid in rel.get("Ids", [])
                    if vid in blocks
                ),
                None,
            )
            if not key_text or val_block is None:
                continue
            val_text, val_conf = extract_block_text_and_conf(val_block, blocks)
            combined_conf = min(
                float(b.get("Confidence", 0.0)),
                key_conf,
                float(val_block.get("Confidence", 0.0)),
                val_conf,
            )
            if key_text in fields and fields[key_text]["confidence"] >= combined_conf:
                continue
            fields[key_text] = {"value": val_text, "confidence": combined_conf}
            confs.append(combined_conf)

        elif b.get("BlockType") == "TABLE":
            grid = {}
            for rel in b.get("Relationships", []):
                if rel.get("Type") == "CHILD":
                    for cid in rel.get("Ids", []):
                        cell = blocks.get(cid)
                        if cell and cell.get("BlockType") == "CELL":
                            cell_text, _ = extract_block_text_and_conf(cell, blocks)
                            grid.setdefault(cell["RowIndex"], {})[
                                cell["ColumnIndex"]
                            ] = cell_text
                            confs.append(float(cell.get("Confidence", 0.0)))
            if grid:
                ordered_rows = [
                    [grid[r][c] for c in sorted(grid[r])] for r in sorted(grid)
                ]
                tables.append(ordered_rows)

    items = [{"table_index": idx, "rows": tbl} for idx, tbl in enumerate(tables)]
    return fields, items, confs
