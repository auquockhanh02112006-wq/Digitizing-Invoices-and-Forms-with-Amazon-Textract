#!/usr/bin/env bash
# Week 3 Security & Privacy: Automated Retention Audit + 5-Step Right-to-Delete SOP Verification
# Uses a dedicated synthetic copy (incoming/invoice/INV_RTD_TEST.jpg) so the 66-doc benchmark remains intact.
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
OUT_DIR="docs/week3-outputs"
mkdir -p "$OUT_DIR"

SRC_SAMPLE="samples/invoice/INV_001.jpg"
TARGET_KEY="incoming/invoice/INV_RTD_TEST.jpg"
DOC_ID=$("$PYTHON_BIN" -c "import hashlib; print(hashlib.sha256('${BUCKET}/${TARGET_KEY}'.encode('utf-8')).hexdigest()[:16])")
AUDIT_FILE="${OUT_DIR}/right_to_delete_audit.json"

echo "=== Week 3 Retention Policy Audit & Right-to-Delete SOP Verification ==="
echo "UTC Time   : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region     : ${AWS_REGION}"
echo "Bucket     : ${BUCKET} | Table: ${TABLE}"
echo "Target Key : ${TARGET_KEY}"
echo "Target ID  : ${DOC_ID}"
aws sts get-caller-identity --output table
echo ""

echo "[0/5] Auditing live Automated Retention controls (S3 Lifecycle, DynamoDB TTL/PITR, CloudWatch Logs):"
aws s3api get-bucket-lifecycle-configuration --bucket "$BUCKET" \
  --query 'Rules[*].{ID:ID,Status:Status,Prefix:Filter.Prefix,ExpireDays:Expiration.Days}' \
  --output table
aws dynamodb describe-time-to-live --table-name "$TABLE" \
  --query 'TimeToLiveDescription.{TTLStatus:TimeToLiveStatus,Attribute:AttributeName}' \
  --output table
aws dynamodb describe-continuous-backups --table-name "$TABLE" \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{PITR:PointInTimeRecoveryStatus,Earliest:EarliestRestorableDateTime,Latest:LatestRestorableDateTime}' \
  --output table
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/docdigitize-" \
  --query 'logGroups[*].{LogGroup:logGroupName,RetentionDays:retentionInDays}' \
  --output table
echo ""

echo "[1/5] Seeding synthetic test document (${TARGET_KEY}) & verifying BEFORE state (S3 + DynamoDB + Export CSV):"
aws s3 cp "$SRC_SAMPLE" "s3://${BUCKET}/${TARGET_KEY}" \
  --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN" --only-show-errors

"$PYTHON_BIN" - "$DOC_ID" <<'PY'
import os, sys, time, boto3
doc_id = sys.argv[1]
tbl = boto3.resource("dynamodb", region_name=os.environ["AWS_REGION"]).Table(os.environ["TABLE"])
for _ in range(30):
    resp = tbl.get_item(Key={"doc_id": doc_id})
    if "Item" in resp:
        it = resp["Item"]
        print(f"  [BEFORE] DynamoDB GetItem FOUND: doc_id={doc_id}, status={it.get('status')}, s3_key={it.get('s3_key')}")
        break
    time.sleep(2)
else:
    raise SystemExit(f"ERROR: Seeded item {doc_id} did not appear in DynamoDB table {tbl.name}")
PY

aws s3api head-object --bucket "$BUCKET" --key "$TARGET_KEY" \
  --query '{BeforeS3Key:`FOUND`,SSE:ServerSideEncryption,ContentLength:ContentLength}' --output table

aws lambda invoke --function-name docdigitize-export-csv "${OUT_DIR}/rtd_before_export.json" >/dev/null
BEFORE_PREFIX=$("$PYTHON_BIN" -c "import json; print(json.load(open('${OUT_DIR}/rtd_before_export.json'))['export_prefix'])")
BEFORE_TOTAL=$("$PYTHON_BIN" -c "import json; print(json.load(open('${OUT_DIR}/rtd_before_export.json'))['total_documents'])")
aws s3 cp "s3://${BUCKET}/${BEFORE_PREFIX}/documents.csv" "${OUT_DIR}/rtd_before_documents.csv" --only-show-errors
BEFORE_CSV_HITS=$("$PYTHON_BIN" -c "print(open('${OUT_DIR}/rtd_before_documents.csv', encoding='utf-8').read().count('${DOC_ID}'))")
echo "  [BEFORE] Export prefix=${BEFORE_PREFIX} | total_documents=${BEFORE_TOTAL} | CSV occurrences of ${DOC_ID}=${BEFORE_CSV_HITS}"
echo ""

echo "[2/5] Executing Right-to-Delete Step 2: Deleting raw file from S3..."
aws s3 rm "s3://${BUCKET}/${TARGET_KEY}"

echo "[3/5] Executing Right-to-Delete Step 3: Deleting structured record from DynamoDB..."
aws dynamodb delete-item \
  --table-name "$TABLE" \
  --key "{\"doc_id\":{\"S\":\"${DOC_ID}\"}}"

echo "[4/5] Executing Right-to-Delete Step 4: Purging stale exports/ & regenerating clean SSE-KMS export..."
aws s3 rm "s3://${BUCKET}/exports/" --recursive --only-show-errors
aws lambda invoke --function-name docdigitize-export-csv "${OUT_DIR}/rtd_after_export.json" >/dev/null
AFTER_PREFIX=$("$PYTHON_BIN" -c "import json; print(json.load(open('${OUT_DIR}/rtd_after_export.json'))['export_prefix'])")
AFTER_TOTAL=$("$PYTHON_BIN" -c "import json; print(json.load(open('${OUT_DIR}/rtd_after_export.json'))['total_documents'])")
echo "  [AFTER] Clean export prefix=${AFTER_PREFIX} | total_documents=${AFTER_TOTAL}"
echo ""

echo "[5/5] Verifying AFTER state across S3, DynamoDB, and all 3 regenerated CSVs + writing PII-free audit log:"
if aws s3api head-object --bucket "$BUCKET" --key "$TARGET_KEY" >/dev/null 2>&1; then
  echo "  ERROR: Object still exists in S3!" >&2
  exit 1
else
  echo "  [AFTER] S3 HeadObject -> 404 NotFound (CONFIRMED DELETED)"
fi

DDB_AFTER=$("$PYTHON_BIN" - "$DOC_ID" <<'PY'
import os, sys, boto3
doc_id = sys.argv[1]
tbl = boto3.resource("dynamodb", region_name=os.environ["AWS_REGION"]).Table(os.environ["TABLE"])
resp = tbl.get_item(Key={"doc_id": doc_id})
print("FOUND" if "Item" in resp else "NOT_FOUND")
PY
)
if [ "$DDB_AFTER" != "NOT_FOUND" ]; then
  echo "  ERROR: Item still exists in DynamoDB!" >&2
  exit 1
fi
echo "  [AFTER] DynamoDB GetItem -> NOT_FOUND (CONFIRMED DELETED)"

CSV_HITS_AFTER=0
for FNAME in documents.csv fields.csv line_items.csv; do
  aws s3 cp "s3://${BUCKET}/${AFTER_PREFIX}/${FNAME}" "${OUT_DIR}/rtd_after_${FNAME}" --only-show-errors
  HITS=$("$PYTHON_BIN" -c "print(open('${OUT_DIR}/rtd_after_${FNAME}', encoding='utf-8').read().count('${DOC_ID}'))")
  echo "  [AFTER] ${AFTER_PREFIX}/${FNAME} occurrences of ${DOC_ID}: ${HITS}"
  CSV_HITS_AFTER=$((CSV_HITS_AFTER + HITS))
done
if [ "$CSV_HITS_AFTER" -ne 0 ]; then
  echo "  ERROR: Deleted doc_id still found in regenerated CSV exports!" >&2
  exit 1
fi

DELETED_UTC=$(date -u +%Y-%m-%dT%H:%M:%SZ)
"$PYTHON_BIN" - "$AUDIT_FILE" "$DOC_ID" "$DELETED_UTC" "$OWNER" "$BUCKET" "$TABLE" "$BEFORE_TOTAL" "$AFTER_TOTAL" "$BEFORE_CSV_HITS" "$AFTER_PREFIX" <<'PY'
import json, sys
out_path, doc_id, deleted_utc, owner, bucket, table, b_tot, a_tot, b_hits, a_prefix = sys.argv[1:]
audit = {
    "operation": "RIGHT_TO_DELETE_SOP",
    "doc_id": doc_id,
    "deleted_at_utc": deleted_utc,
    "executed_by": owner,
    "pii_stored_in_audit": False,
    "scope": {"s3_bucket": bucket, "dynamodb_table": table},
    "before_verification": {
        "s3_object_present": True,
        "dynamodb_item_present": True,
        "export_total_documents": int(b_tot),
        "csv_doc_id_occurrences": int(b_hits),
    },
    "after_verification": {
        "s3_object_present": False,
        "dynamodb_item_present": False,
        "clean_export_prefix": a_prefix,
        "export_total_documents": int(a_tot),
        "csv_doc_id_occurrences": 0,
    },
    "pitr_compliance_note": (
        "Deleted record remains CMK-encrypted inside DynamoDB PITR continuous backups until the 35-day rolling "
        "window expires or CMK Crypto-Shredding is executed. Any DR restore prior to expiration must replay "
        "DeleteItem against this suppression doc_id."
    ),
}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(audit, f, indent=2)
print(json.dumps(audit, indent=2))
PY

rm -f "${OUT_DIR}/rtd_before_export.json" "${OUT_DIR}/rtd_after_export.json" \
      "${OUT_DIR}/rtd_before_documents.csv" "${OUT_DIR}/rtd_after_documents.csv" \
      "${OUT_DIR}/rtd_after_fields.csv" "${OUT_DIR}/rtd_after_line_items.csv"

echo ""
echo "Saved PII-free deletion audit record to ${AUDIT_FILE}"
echo "=== Right-to-Delete Verification PASSED ==="
