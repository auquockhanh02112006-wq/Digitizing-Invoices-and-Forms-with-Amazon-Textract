#!/usr/bin/env bash
# Week 2 End-to-End Verification: 2 Lambdas + S3 Trigger + 3 Document Flows (PROCESSED & NEEDS_REVIEW) + CSV Export
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
OUT_DIR="docs/week2-outputs"
mkdir -p "$OUT_DIR"

echo "=== Week 2 Pipeline & 3-Flow Quality Gate Verification ==="
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region   : ${AWS_REGION}"
echo "Bucket   : ${BUCKET} | Table: ${TABLE}"
aws sts get-caller-identity --output table
echo ""

echo "[1/5] Verifying 2 Lambda functions, S3 incoming/ trigger & 14-day Log Retention:"
aws lambda list-functions \
  --query "Functions[?starts_with(FunctionName,'docdigitize-')].{Name:FunctionName,Runtime:Runtime,Timeout:Timeout,Memory:MemorySize}" \
  --output table
aws s3api get-bucket-notification-configuration --bucket "$BUCKET" \
  --query 'LambdaFunctionConfigurations[*].{Id:Id,Events:Events[0],Prefix:Filter.Key.FilterRules[0].Value}' \
  --output table
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/docdigitize-" \
  --query 'logGroups[*].{LogGroup:logGroupName,RetentionDays:retentionInDays}' \
  --output table
echo ""

echo "[2/5] Resetting DynamoDB table ${TABLE} for clean 6-document Week 2 test batch..."
"$PYTHON_BIN" - <<'PY'
import os, boto3
ddb = boto3.resource("dynamodb", region_name=os.environ["AWS_REGION"])
tbl = ddb.Table(os.environ["TABLE"])
scan = tbl.scan(ProjectionExpression="doc_id")
items = scan.get("Items", [])
with tbl.batch_writer() as bw:
    for it in items:
        bw.delete_item(Key={"doc_id": it["doc_id"]})
print(f"  Cleared {len(items)} existing item(s) from {tbl.name}.")
PY
echo ""

echo "[3/5] Uploading 6 representative documents across 3 flows (1 clean + 1 degraded per flow) with SSE-KMS..."
SAMPLES=(
  "samples/invoice/INV_001.jpg:incoming/invoice/INV_001.jpg"
  "samples/invoice/INV_021.jpg:incoming/invoice/INV_021.jpg"
  "samples/receipt/RCP_001.jpg:incoming/receipt/RCP_001.jpg"
  "samples/receipt/RCP_021.jpg:incoming/receipt/RCP_021.jpg"
  "samples/form/FRM_001.png:incoming/form/FRM_001.png"
  "samples/form/FRM_022.png:incoming/form/FRM_022.png"
)

for PAIR in "${SAMPLES[@]}"; do
  SRC="${PAIR%%:*}"
  DST="${PAIR##*:}"
  aws s3 cp "$SRC" "s3://${BUCKET}/${DST}" \
    --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN" >/dev/null
  echo "  Uploaded ${SRC} -> s3://${BUCKET}/${DST}"
done

echo ""
echo "[4/5] Waiting for S3 -> Lambda (docdigitize-process-document) to process all 6 documents..."
"$PYTHON_BIN" - <<'PY'
import os, time, boto3

ddb = boto3.resource("dynamodb", region_name=os.environ["AWS_REGION"])
tbl = ddb.Table(os.environ["TABLE"])

for attempt in range(30):
    items = tbl.scan().get("Items", [])
    if len(items) >= 6:
        break
    time.sleep(2)
else:
    raise SystemExit(f"ERROR: Expected 6 items in {tbl.name}, found {len(items)}")

items.sort(key=lambda x: (x.get("doc_type", ""), x.get("s3_key", "")))
print(f"\n{'DOC_TYPE':<9} | {'FILE':<12} | {'API':<15} | {'STATUS':<12} | {'AVG%':>6} | {'MIN%':>6} | REVIEW REASONS")
print("-" * 110)
for it in items:
    fname = it.get("s3_key", "").split("/")[-1]
    reasons = "; ".join(it.get("review_reasons", [])) or "-"
    print(
        f"{it.get('doc_type',''):<9} | {fname:<12} | {it.get('textract_api',''):<15} | "
        f"{it.get('status',''):<12} | {str(it.get('avg_confidence','')):>6} | "
        f"{str(it.get('min_confidence','')):>6} | {reasons}"
    )
PY
echo ""

echo "[5/5] Invoking docdigitize-export-csv & downloading exported CSV/JSON outputs to ${OUT_DIR}/..."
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
echo "Saved Week 2 exported files to ${OUT_DIR}/:"
ls -lh "${OUT_DIR}"
echo "=== Week 2 Verification Complete! Check inbox ${ALERT_EMAIL} for SNS Manual Review emails ==="
