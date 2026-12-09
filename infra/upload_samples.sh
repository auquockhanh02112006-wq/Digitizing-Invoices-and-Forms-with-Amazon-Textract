#!/usr/bin/env bash
# Batch upload all 66 synthetic documents to S3 with mandatory SSE-KMS + CMK headers
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
UPLOAD_DELAY="${UPLOAD_DELAY:-0.4}"

if [ ! -d "samples/invoice" ] || [ ! -d "samples/receipt" ] || [ ! -d "samples/form" ]; then
  echo "ERROR: samples/ directories not found. Run '${PYTHON_BIN} eval/generate_samples.py' first." >&2
  exit 1
fi

TOTAL=0
echo "=== Starting Batch Upload to s3://${BUCKET}/incoming/ (UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="
for DOC_TYPE in invoice receipt form; do
  for FILE in samples/"${DOC_TYPE}"/*; do
    [ -f "$FILE" ] || continue
    BASENAME=$(basename "$FILE")
    KEY="incoming/${DOC_TYPE}/${BASENAME}"
    aws s3 cp "$FILE" "s3://${BUCKET}/${KEY}" \
      --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN" --only-show-errors
    TOTAL=$((TOTAL + 1))
    echo "[${TOTAL}] Uploaded ${KEY}"
    sleep "$UPLOAD_DELAY"
  done
done

echo "=== Uploaded ${TOTAL} documents. Wait ~30-60s for Lambda/Textract to finish processing all items. ==="
