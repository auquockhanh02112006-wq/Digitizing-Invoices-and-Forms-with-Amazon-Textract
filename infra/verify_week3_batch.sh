#!/usr/bin/env bash
# Week 3 Verification: CloudWatch Dashboard/Alarms + Batch 66 Documents + CSV/JSON Export
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

OUT_DIR="docs/week3-outputs"
mkdir -p "$OUT_DIR"

DASHBOARD_NAME="${PROJECT}-Dashboard"
ALARM_FAILED="${PROJECT}-FailedDocuments"
ALARM_REVIEW="${PROJECT}-HighManualReviewRate"

echo "=== Week 3 Batch 66 & CloudWatch Verification ==="
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region   : ${AWS_REGION}"
echo "Bucket   : ${BUCKET} | Table: ${TABLE}"
aws sts get-caller-identity --output table
echo ""

echo "[1/4] Verifying CloudWatch Dashboard (Metric Math) & 2 Alarms:"
aws cloudwatch list-dashboards --dashboard-name-prefix "${PROJECT}" \
  --query 'DashboardEntries[*].{DashboardName:DashboardName,LastModified:LastModified,Size:Size}' \
  --output table
aws cloudwatch describe-alarms --alarm-names "${ALARM_FAILED}" "${ALARM_REVIEW}" \
  --query 'MetricAlarms[*].{AlarmName:AlarmName,State:StateValue,Threshold:Threshold,Comparison:ComparisonOperator,EvalPeriods:EvaluationPeriods}' \
  --output table
echo ""

echo "[2/4] Waiting for all 66 documents in DynamoDB table '${TABLE}'..."
"$PYTHON_BIN" - <<'PY'
import os, time, collections, boto3

ddb = boto3.resource("dynamodb", region_name=os.environ["AWS_REGION"])
tbl = ddb.Table(os.environ["TABLE"])

def scan_all():
    items, kw = [], {}
    while True:
        resp = tbl.scan(**kw)
        items.extend(resp.get("Items", []))
        if "LastEvaluatedKey" not in resp:
            return items
        kw["ExclusiveStartKey"] = resp["LastEvaluatedKey"]

items = []
for attempt in range(45):
    items = scan_all()
    if len(items) >= 66:
        break
    print(f"  Waiting... {len(items)}/66 items processed (attempt {attempt + 1}/45)")
    time.sleep(4)

print(f"\nTotal DynamoDB items found: {len(items)}")
if len(items) < 66:
    raise SystemExit(f"ERROR: Expected at least 66 items in {tbl.name}, found {len(items)}")

by_type = collections.defaultdict(lambda: collections.Counter())
for it in items:
    dt = it.get("doc_type", "unknown")
    st = it.get("status", "UNKNOWN")
    by_type[dt][st] += 1

print(f"\n{'DOC_TYPE':<10} | {'TOTAL':>5} | {'PROCESSED':>9} | {'NEEDS_REVIEW':>12} | {'FAILED':>6} | {'REVIEW %':>8}")
print("-" * 66)
grand_total = grand_proc = grand_rev = grand_fail = 0
for dt in sorted(by_type):
    c = by_type[dt]
    tot = sum(c.values())
    proc = c["PROCESSED"]
    rev = c["NEEDS_REVIEW"]
    fail = c["FAILED"]
    pct = 100.0 * rev / max(tot, 1)
    grand_total += tot
    grand_proc += proc
    grand_rev += rev
    grand_fail += fail
    print(f"{dt:<10} | {tot:>5} | {proc:>9} | {rev:>12} | {fail:>6} | {pct:>7.2f}%")
print("-" * 66)
print(
    f"{'TOTAL':<10} | {grand_total:>5} | {grand_proc:>9} | {grand_rev:>12} | "
    f"{grand_fail:>6} | {100.0 * grand_rev / max(grand_total, 1):>7.2f}%"
)
PY
echo ""

echo "[3/4] Invoking docdigitize-export-csv for 66-document batch..."
aws lambda invoke --function-name docdigitize-export-csv "${OUT_DIR}/invoke_response.json" >/dev/null
EXPORT_PREFIX=$("$PYTHON_BIN" -c "import json; d=json.load(open('${OUT_DIR}/invoke_response.json')); print(d['export_prefix'])")
cat "${OUT_DIR}/invoke_response.json"
echo ""

for FNAME in documents.csv fields.csv line_items.csv quality_summary.json; do
  aws s3 cp "s3://${BUCKET}/${EXPORT_PREFIX}/${FNAME}" "${OUT_DIR}/${FNAME}" >/dev/null
done

aws s3api head-object --bucket "$BUCKET" --key "${EXPORT_PREFIX}/documents.csv" \
  --query '{ExportedKey:`documents.csv`,SSE:ServerSideEncryption,KMSKey:SSEKMSKeyId,BucketKey:BucketKeyEnabled}' \
  --output table
rm -f "${OUT_DIR}/invoke_response.json"
echo ""

echo "[4/4] Checking CloudWatch Alarm states after batch ingestion:"
aws cloudwatch describe-alarms --alarm-names "${ALARM_FAILED}" "${ALARM_REVIEW}" \
  --query 'MetricAlarms[*].{AlarmName:AlarmName,State:StateValue,Reason:StateReason,Updated:StateUpdatedTimestamp}' \
  --output table

echo "Saved Week 3 batch outputs to ${OUT_DIR}/:"
ls -lh "${OUT_DIR}"
echo "=== Week 3 Batch 66 Verification Complete ==="
