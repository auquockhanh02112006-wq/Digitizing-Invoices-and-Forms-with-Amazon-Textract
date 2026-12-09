#!/usr/bin/env bash
# Advanced Requirement #4: Automated DynamoDB PITR DR Drill with SHA-256 Integrity Check, RPO & RTO
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

DDB_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-ddb --query KeyMetadata.Arn --output text)
S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
TOPIC_ARN=$(aws sns list-topics --query "Topics[?contains(TopicArn,'${TOPIC}')].TopicArn" --output text)

mkdir -p docs
LOG_FILE="docs/dr-drill-log.txt"
PITR_WAIT_SECONDS="${PITR_WAIT_SECONDS:-330}"

ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log() { echo "$(ts) | $*" | tee -a "$LOG_FILE"; }

# Deterministic count + SHA-256 checksum across all items (order-independent)
table_checksum() {
  "$PYTHON_BIN" -c "
import boto3, hashlib, json, sys
tbl = boto3.resource('dynamodb').Table(sys.argv[1])
items, kw = [], {}
while True:
    r = tbl.scan(**kw)
    items.extend(r.get('Items', []))
    if 'LastEvaluatedKey' not in r:
        break
    kw['ExclusiveStartKey'] = r['LastEvaluatedKey']
items.sort(key=lambda x: x['doc_id'])
digest = hashlib.sha256(json.dumps(items, sort_keys=True, default=str).encode('utf-8')).hexdigest()
print(f'{len(items)}:{digest}')
" "$1"
}

iso_diff_seconds() {
  "$PYTHON_BIN" -c "
import sys
from datetime import datetime, timezone
t_fail = int(sys.argv[1])
latest_iso = sys.argv[2].replace('Z', '+00:00')
t_latest = datetime.fromisoformat(latest_iso).astimezone(timezone.utc).timestamp()
print(max(0, round(t_fail - t_latest, 2)))
" "$1" "$2"
}

log "=== START DYNAMODB PITR DR DRILL ==="
log "Region=${AWS_REGION} | Project=${PROJECT} | Owner=${OWNER} | SourceTable=${TABLE}"
aws sts get-caller-identity | tee -a "$LOG_FILE"

# 1) Baseline Count + SHA-256 Checksum
BASE_SNAP=$(table_checksum "$TABLE")
log "BASELINE Snapshot (count:sha256) = ${BASE_SNAP}"

# Wait so PITR LatestRestorableDateTime advances past all recently ingested items
log "Waiting ${PITR_WAIT_SECONDS}s to ensure PITR LatestRestorableDateTime captures all items..."
sleep "$PITR_WAIT_SECONDS"

RESTORE_POINT=$(aws dynamodb describe-continuous-backups --table-name "$TABLE" \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.LatestRestorableDateTime' \
  --output text)
log "Safe RESTORE_POINT (LatestRestorableDateTime) = ${RESTORE_POINT}"

# 2) Simulated Disaster: Mass delete all items in the primary table
T_FAIL=$(date +%s)
FAIL_UTC=$(ts)
LATEST_AT_FAIL=$(aws dynamodb describe-continuous-backups --table-name "$TABLE" \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.LatestRestorableDateTime' \
  --output text)
ACTUAL_RPO=$(iso_diff_seconds "$T_FAIL" "$LATEST_AT_FAIL")
log "SIMULATED FAILURE at ${FAIL_UTC} (LatestRestorableDateTime=${LATEST_AT_FAIL}, Actual RPO=${ACTUAL_RPO}s)"

"$PYTHON_BIN" -c "
import boto3, sys
tbl = boto3.resource('dynamodb').Table(sys.argv[1])
items, kw = [], {'ProjectionExpression': 'doc_id'}
while True:
    r = tbl.scan(**kw)
    items.extend(r.get('Items', []))
    if 'LastEvaluatedKey' not in r:
        break
    kw['ExclusiveStartKey'] = r['LastEvaluatedKey']
with tbl.batch_writer() as batch:
    for it in items:
        batch.delete_item(Key={'doc_id': it['doc_id']})
print(f'Deleted {len(items)} items from {sys.argv[1]}')
" "$TABLE" | tee -a "$LOG_FILE"

log "Post-failure Snapshot = $(table_checksum "$TABLE")"

# 3) Restore PITR into a new CMK-encrypted table
T_RESTORE_START=$(date +%s)
RESTORED_TABLE="${TABLE}-restored"
log "Triggering restore-table-to-point-in-time -> ${RESTORED_TABLE}"
aws dynamodb restore-table-to-point-in-time \
  --source-table-name "$TABLE" \
  --target-table-name "$RESTORED_TABLE" \
  --restore-date-time "$RESTORE_POINT" \
  --sse-specification-override Enabled=true,SSEType=KMS,KMSMasterKeyId="$DDB_KEY_ARN" >/dev/null

# Custom 10s polling loop (avoids 500s timeout of 'aws dynamodb wait table-exists')
while true; do
  STATUS=$(aws dynamodb describe-table --table-name "$RESTORED_TABLE" \
    --query 'Table.TableStatus' --output text 2>/dev/null || echo "CREATING")
  if [ "$STATUS" = "ACTIVE" ]; then
    break
  fi
  sleep 10
done
T_ACTIVE=$(date +%s)
log "Restored table ${RESTORED_TABLE} is ACTIVE (Restore API duration = $((T_ACTIVE - T_RESTORE_START))s)"

# 4) Verify 100% Data Integrity via Count + SHA-256
RESTORED_SNAP=$(table_checksum "$RESTORED_TABLE")
log "RESTORED Snapshot (count:sha256) = ${RESTORED_SNAP}"
if [ "$BASE_SNAP" = "$RESTORED_SNAP" ]; then
  log "INTEGRITY CHECK PASSED: 100% Item Count & SHA-256 Hash Match!"
else
  log "WARNING: Checksum mismatch! Baseline=${BASE_SNAP} vs Restored=${RESTORED_SNAP}"
  exit 1
fi

# 5) Re-apply non-copied operational settings (Tags, PITR, TTL) & Cutover Lambdas
TABLE_ARN=$(aws dynamodb describe-table --table-name "$RESTORED_TABLE" --query 'Table.TableArn' --output text)
aws dynamodb tag-resource --resource-arn "$TABLE_ARN" \
  --tags Key=Project,Value="${PROJECT}" Key=Owner,Value="${OWNER}"
aws dynamodb update-continuous-backups --table-name "$RESTORED_TABLE" \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true >/dev/null
aws dynamodb update-time-to-live --table-name "$RESTORED_TABLE" \
  --time-to-live-specification Enabled=true,AttributeName=expires_at >/dev/null

aws lambda update-function-configuration --function-name docdigitize-process-document \
  --environment "Variables={TABLE_NAME=${RESTORED_TABLE},ALERT_TOPIC_ARN=${TOPIC_ARN},AVG_CONF_THRESHOLD=90.0,FIELD_CONF_THRESHOLD=82.0,RETENTION_DAYS=90}" >/dev/null
aws lambda update-function-configuration --function-name docdigitize-export-csv \
  --environment "Variables={TABLE_NAME=${RESTORED_TABLE},BUCKET=${BUCKET},KMS_KEY_ARN=${S3_KEY_ARN}}" >/dev/null

T_DONE=$(date +%s)
ACTUAL_RTO=$((T_DONE - T_FAIL))
log "SERVICE CUTOVER COMPLETED. Actual RPO = ${ACTUAL_RPO} seconds | Actual RTO = ${ACTUAL_RTO} seconds"
log "=== END DYNAMODB PITR DR DRILL ==="
