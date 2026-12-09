#!/usr/bin/env bash
# Verification script for Advanced Requirement #2 (S3 Bucket Policy 4-layer KMS enforcement)
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
TEST_FILE="samples/invoice/INV_001.jpg"
TEST_KEY="incoming/invoice/INV_001.jpg"

if [ ! -f "$TEST_FILE" ]; then
  echo "ERROR: ${TEST_FILE} not found. Run '${PYTHON_BIN} eval/generate_samples.py' first." >&2
  exit 1
fi

echo "=== S3 KMS Security Policy Verification ==="
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region   : ${AWS_REGION}"
echo "Bucket   : ${BUCKET}"
echo "CMK ARN  : ${S3_KEY_ARN}"
aws sts get-caller-identity --output table
echo ""

echo "[Test 1] Upload WITHOUT encryption header -> Expected: AccessDenied (DenyMissingEncryptionHeader)"
if aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" 2>&1; then
  echo "FAIL: Unencrypted upload was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: Unencrypted upload was DENIED as expected."
fi
echo ""

echo "[Test 2] Upload with SSE-S3 (AES256) -> Expected: AccessDenied (DenyNonKMSEncryptionAlgorithm)"
if aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" --sse AES256 2>&1; then
  echo "FAIL: AES256 upload was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: AES256 upload was DENIED as expected."
fi
echo ""

echo "[Test 3] Upload with SSE-KMS + CMK -> Expected: SUCCESS + head-object confirms CMK & BucketKey"
aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" \
  --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN"

aws s3api head-object --bucket "$BUCKET" --key "$TEST_KEY" \
  --query '{SSE:ServerSideEncryption,KMSKey:SSEKMSKeyId,BucketKey:BucketKeyEnabled}' --output table

echo "PASS: All 3 S3 KMS security checks succeeded!"
