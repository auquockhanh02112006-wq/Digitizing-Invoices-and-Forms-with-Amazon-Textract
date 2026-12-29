#!/usr/bin/env bash
# Week 4 Reproducibility & Consistency Verification Script
# Modes:
#   bash infra/verify_reproducibility.sh                      # Offline: bash -n, pytest, eval CSV/JSON consistency
#   bash infra/verify_reproducibility.sh --live               # Offline + idempotent re-run of infra/01..06 & 1-doc E2E smoke test
#   bash infra/verify_reproducibility.sh --live --clean-first # Offline + cleanup (keep KMS) -> rebuild infra/01..06 -> E2E smoke test
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh

LIVE_MODE=0
CLEAN_FIRST=0
for arg in "$@"; do
  case "$arg" in
    --live) LIVE_MODE=1 ;;
    --clean-first) CLEAN_FIRST=1 ;;
    *)
      echo "Unknown option: $arg" >&2
      echo "Usage: bash infra/verify_reproducibility.sh [--live] [--clean-first]" >&2
      exit 1
      ;;
  esac
done

OUT_DIR="docs/week4-outputs"
mkdir -p "$OUT_DIR"
LOG_FILE="${OUT_DIR}/reproducibility_output.txt"
: > "$LOG_FILE"

run_and_log() {
  "$@" 2>&1 | tee -a "$LOG_FILE"
}

echo "=== Week 4 Reproducibility & Consistency Verification ===" | tee -a "$LOG_FILE"
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee -a "$LOG_FILE"
echo "Mode     : $([ "$LIVE_MODE" -eq 1 ] && echo "LIVE AWS (clean_first=${CLEAN_FIRST})" || echo "OFFLINE LOCAL")" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"

echo "[1/3] Checking Bash syntax (bash -n) across all infra/*.sh scripts..." | tee -a "$LOG_FILE"
SCRIPT_COUNT=0
for f in infra/*.sh; do
  bash -n "$f"
  SCRIPT_COUNT=$((SCRIPT_COUNT + 1))
done
echo "PASS: ${SCRIPT_COUNT}/${SCRIPT_COUNT} Bash scripts passed syntax check." | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"

echo "[2/3] Running local unit test suite (pytest -v)..." | tee -a "$LOG_FILE"
run_and_log "$PYTHON_BIN" -m pytest -v
echo "" | tee -a "$LOG_FILE"

echo "[3/3] Auditing eval/results/ consistency (per_field_metrics.csv vs evaluation_summary.json vs error_cases.json)..." | tee -a "$LOG_FILE"
"$PYTHON_BIN" - <<'PY' | tee -a "$LOG_FILE"
import csv, json, pathlib

csv_path = pathlib.Path("eval/results/per_field_metrics.csv")
sum_path = pathlib.Path("eval/results/evaluation_summary.json")
err_path = pathlib.Path("eval/results/error_cases.json")

with csv_path.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

field_rows = [r for r in rows if r["doc_type"] != "MACRO_AVG"]
macro_rows = [r for r in rows if r["doc_type"] == "MACRO_AVG"]
assert len(field_rows) == 18, f"Expected 18 per-field rows, got {len(field_rows)}"
assert len(macro_rows) == 1, "Missing MACRO_AVG row"

perfect_fields = [r for r in field_rows if float(r["f1"]) == 1.0]
sub_perfect = [r for r in field_rows if float(r["f1"]) < 1.0]

summary = json.loads(sum_path.read_text(encoding="utf-8"))
errors = json.loads(err_path.read_text(encoding="utf-8"))

assert len(perfect_fields) == 13, f"Expected 13/18 fields with F1=1.0000, got {len(perfect_fields)}"
assert summary["total_documents_evaluated"] == 66
assert summary["macro_avg"]["precision"] == float(macro_rows[0]["precision"])
assert summary["macro_avg"]["recall"] == float(macro_rows[0]["recall"])
assert summary["macro_avg"]["f1"] == float(macro_rows[0]["f1"])
assert summary["error_document_count"] == len(errors) == 13

caught = sum(1 for e in errors if e["caught_by_quality_gate"])
missed = sum(1 for e in errors if not e["caught_by_quality_gate"])
assert caught == summary["quality_gate_matrix"]["error_and_flagged"] == 11
assert missed == summary["quality_gate_matrix"]["error_not_flagged"] == 2

print(f"PASS: {len(perfect_fields)}/{len(field_rows)} fields achieved F1 = 1.0000.")
print("  Fields < 1.0000:")
for r in sub_perfect:
    print(f"    - {r['doc_type']}/{r['field']}: P={r['precision']} R={r['recall']} F1={r['f1']}")
print(
    f"  Macro Avg: P={summary['macro_avg']['precision']:.4f} | "
    f"R={summary['macro_avg']['recall']:.4f} | F1={summary['macro_avg']['f1']:.4f}"
)
print(
    f"  Error Catch Rate: {summary['quality_gate_error_catch_rate_pct']:.2f}% "
    f"({caught}/{len(errors)} caught, {missed} missed)"
)
PY
echo "" | tee -a "$LOG_FILE"

if [ "$LIVE_MODE" -eq 0 ]; then
  echo "=== Offline Reproducibility Checks PASSED (run with --live to verify AWS rebuild & E2E) ===" | tee -a "$LOG_FILE"
  exit 0
fi

require_aws_session
echo "=== Starting LIVE AWS Reproducibility Verification ===" | tee -a "$LOG_FILE"
run_and_log aws sts get-caller-identity --output table
echo "" | tee -a "$LOG_FILE"

T_START=$(date +%s)

if [ "$CLEAN_FIRST" -eq 1 ]; then
  echo "[Live 0/4] Running infra/cleanup.sh (preserving 2 CMKs for clean rebuild)..." | tee -a "$LOG_FILE"
  run_and_log bash infra/cleanup.sh
  # Reload env so a fresh unique bucket name is generated
  unset BUCKET
  # shellcheck disable=SC1091
  source infra/00_env.sh
  echo "  Fresh bucket name generated: ${BUCKET}" | tee -a "$LOG_FILE"
  echo "" | tee -a "$LOG_FILE"
fi

echo "[Live 1/4] Executing provisioning runbook infra/01_kms.sh -> infra/06_cloudwatch.sh..." | tee -a "$LOG_FILE"
for STEP in infra/01_kms.sh infra/02_s3.sh infra/03_dynamodb.sh infra/04_sns.sh infra/05_lambda.sh infra/06_cloudwatch.sh; do
  echo "--- Running ${STEP} ---" | tee -a "$LOG_FILE"
  run_and_log bash "$STEP"
done
T_PROVISION=$(date +%s)
echo "Provisioning elapsed: $((T_PROVISION - T_START))s" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"

echo "[Live 2/4] Running S3 4-layer security verification (infra/test_security.sh)..." | tee -a "$LOG_FILE"
run_and_log bash infra/test_security.sh
echo "" | tee -a "$LOG_FILE"

echo "[Live 3/4] Running 1-document E2E smoke test (INV_001.jpg -> Lambda -> Textract -> DynamoDB -> export-csv)..." | tee -a "$LOG_FILE"
S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
SMOKE_KEY="incoming/invoice/INV_001.jpg"
run_and_log aws s3 cp samples/invoice/INV_001.jpg "s3://${BUCKET}/${SMOKE_KEY}" \
  --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN"

DOC_ID=$("$PYTHON_BIN" -c "import hashlib; print(hashlib.sha256('${BUCKET}/${SMOKE_KEY}'.encode()).hexdigest()[:16])")
echo "  Waiting for doc_id=${DOC_ID} in DynamoDB table '${TABLE}'..." | tee -a "$LOG_FILE"
FOUND=0
for i in $(seq 1 20); do
  ITEM_STATUS=$(aws dynamodb get-item --table-name "$TABLE" \
    --key "{\"doc_id\":{\"S\":\"${DOC_ID}\"}}" \
    --query 'Item.status.S' --output text 2>/dev/null || echo "None")
  if [ "$ITEM_STATUS" != "None" ] && [ -n "$ITEM_STATUS" ]; then
    echo "  PASS: DynamoDB item ${DOC_ID} found with status=${ITEM_STATUS} (attempt ${i})." | tee -a "$LOG_FILE"
    FOUND=1
    break
  fi
  sleep 3
done
if [ "$FOUND" -ne 1 ]; then
  echo "ERROR: Timed out waiting for ${DOC_ID} in ${TABLE}." | tee -a "$LOG_FILE" >&2
  exit 1
fi

aws lambda invoke --function-name docdigitize-export-csv "${OUT_DIR}/repro_export_response.json" >/dev/null
echo "  export-csv response: $(cat "${OUT_DIR}/repro_export_response.json")" | tee -a "$LOG_FILE"
EXPORT_PREFIX=$("$PYTHON_BIN" -c "import json; d=json.load(open('${OUT_DIR}/repro_export_response.json')); assert d.get('total_documents', 0) >= 1, d; print(d['export_prefix'])")
run_and_log aws s3api head-object --bucket "$BUCKET" --key "${EXPORT_PREFIX}/documents.csv" \
  --query '{ExportedKey:`documents.csv`,SSE:ServerSideEncryption,KMSKey:SSEKMSKeyId,BucketKey:BucketKeyEnabled}' --output table
rm -f "${OUT_DIR}/repro_export_response.json"
echo "" | tee -a "$LOG_FILE"

echo "[Live 4/4] Verifying CloudWatch Dashboard & 2 Alarms presence..." | tee -a "$LOG_FILE"
run_and_log aws cloudwatch list-dashboards --dashboard-name-prefix "${PROJECT}" \
  --query 'DashboardEntries[*].{DashboardName:DashboardName,LastModified:LastModified}' --output table
run_and_log aws cloudwatch describe-alarms \
  --alarm-names "${PROJECT}-FailedDocuments" "${PROJECT}-HighManualReviewRate" \
  --query 'MetricAlarms[*].{AlarmName:AlarmName,State:StateValue,Threshold:Threshold}' --output table

T_END=$(date +%s)
echo "" | tee -a "$LOG_FILE"
echo "=== LIVE AWS Reproducibility Verification PASSED (total $((T_END - T_START))s) ===" | tee -a "$LOG_FILE"
if [ "$CLEAN_FIRST" -eq 1 ]; then
  echo "REMINDER: SNS topic was recreated -> open ${ALERT_EMAIL} and click 'Confirm subscription' before recording Demo." | tee -a "$LOG_FILE"
fi
echo "Saved log to ${LOG_FILE}" | tee -a "$LOG_FILE"
