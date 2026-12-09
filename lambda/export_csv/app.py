"""AWS Lambda: Export DynamoDB records into 3 CSV files + quality_summary.json with SSE-KMS."""

import csv
import io
import json
import logging
import os
from collections import Counter
from datetime import datetime, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
s3 = boto3.client("s3", region_name=AWS_REGION)
table = boto3.resource("dynamodb", region_name=AWS_REGION).Table(
    os.environ.get("TABLE_NAME", "Documents")
)
BUCKET = os.environ.get("BUCKET", "")
KMS_KEY_ARN = os.environ.get("KMS_KEY_ARN", "")


def scan_all_items() -> list[dict]:
    items, kwargs = [], {}
    while True:
        resp = table.scan(**kwargs)
        items.extend(resp.get("Items", []))
        if "LastEvaluatedKey" not in resp:
            return items
        kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]


def render_csv(headers: list[str], rows: list[list]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    writer.writerows(rows)
    return buf.getvalue()


def put_encrypted_s3(key: str, content: str, content_type: str):
    """Explicitly pass SSE-KMS + CMK ARN to satisfy the 4-layer S3 Bucket Policy."""
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=content.encode("utf-8"),
        ContentType=content_type,
        ServerSideEncryption="aws:kms",
        SSEKMSKeyId=KMS_KEY_ARN,
    )


def handler(event, context):
    items = scan_all_items()
    items.sort(key=lambda x: (x.get("doc_type", ""), x.get("s3_key", ""), x.get("doc_id", "")))
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    prefix = f"exports/{ts}"

    doc_rows = [
        [
            i["doc_id"],
            i.get("doc_type", ""),
            i.get("s3_key", ""),
            i.get("status", ""),
            i.get("avg_confidence", ""),
            i.get("min_confidence", ""),
            i.get("needs_review", ""),
            "; ".join(i.get("review_reasons", [])),
            i.get("processed_at", ""),
        ]
        for i in items
    ]
    put_encrypted_s3(
        f"{prefix}/documents.csv",
        render_csv(
            [
                "doc_id",
                "doc_type",
                "s3_key",
                "status",
                "avg_confidence",
                "min_confidence",
                "needs_review",
                "review_reasons",
                "processed_at",
            ],
            doc_rows,
        ),
        "text/csv",
    )

    field_rows = [
        [
            i["doc_id"],
            i.get("doc_type", ""),
            fname,
            fmeta.get("value", ""),
            fmeta.get("confidence", ""),
        ]
        for i in items
        for fname, fmeta in sorted(i.get("fields", {}).items())
    ]
    put_encrypted_s3(
        f"{prefix}/fields.csv",
        render_csv(
            ["doc_id", "doc_type", "field_name", "extracted_value", "confidence"],
            field_rows,
        ),
        "text/csv",
    )

    line_rows = [
        [
            i["doc_id"],
            i.get("doc_type", ""),
            json.dumps(li, ensure_ascii=False, default=str),
        ]
        for i in items
        for li in i.get("line_items", [])
    ]
    put_encrypted_s3(
        f"{prefix}/line_items.csv",
        render_csv(["doc_id", "doc_type", "line_item_or_table_json"], line_rows),
        "text/csv",
    )

    totals, reviews = Counter(), Counter()
    for i in items:
        dtype = i.get("doc_type", "unknown")
        totals[dtype] += 1
        if i.get("needs_review"):
            reviews[dtype] += 1

    grand_total = sum(totals.values())
    grand_review = sum(reviews.values())
    summary = {
        "generated_at": ts,
        "total_documents": grand_total,
        "manual_review_count": grand_review,
        "manual_review_proportion_pct": round(
            100.0 * grand_review / max(grand_total, 1), 2
        ),
        "by_doc_type": {
            dt: {
                "total": totals[dt],
                "needs_review": reviews[dt],
                "proportion_pct": round(100.0 * reviews[dt] / totals[dt], 2),
            }
            for dt in sorted(totals)
        },
    }
    put_encrypted_s3(
        f"{prefix}/quality_summary.json",
        json.dumps(summary, indent=2),
        "application/json",
    )
    logger.info("Exported %d documents to s3://%s/%s/", grand_total, BUCKET, prefix)
    return {"export_prefix": prefix, **summary}
