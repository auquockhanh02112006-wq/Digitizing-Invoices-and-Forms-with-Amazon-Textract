#!/usr/bin/env bash
# Verification script for S3 Bucket Policy 4-layer KMS & TLS enforcement (Week 2)
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
DDB_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-ddb --query KeyMetadata.Arn --output text)
TEST_FILE="samples/invoice/INV_001.jpg"
TEST_KEY="security-check/INV_001.jpg"

if [ ! -f "$TEST_FILE" ]; then
  echo "ERROR: ${TEST_FILE} not found. Run '${PYTHON_BIN} eval/generate_samples.py' first." >&2
  exit 1
fi

echo "=== S3 4-Layer Bucket Policy Security Verification ==="
echo "UTC Time   : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region     : ${AWS_REGION}"
echo "Bucket     : ${BUCKET}"
echo "S3 CMK ARN : ${S3_KEY_ARN}"
echo "DDB CMK ARN: ${DDB_KEY_ARN}"
aws sts get-caller-identity --output table
echo ""

echo "[Layer 1 - DenyNonTLSRequests] Request over plain HTTP (ListObjectsV2) -> Expected: AccessDenied"
if aws s3api list-objects-v2 --bucket "$BUCKET" \
  --endpoint-url "http://s3.${AWS_REGION}.amazonaws.com" 2>&1; then
  echo "FAIL: Non-TLS HTTP request was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: Non-TLS HTTP request was DENIED as expected."
fi
echo ""

echo "[Layer 2 - DenyMissingEncryptionHeader] Upload WITHOUT SSE header -> Expected: AccessDenied"
if aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" 2>&1; then
  echo "FAIL: Unencrypted upload was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: Upload without SSE header was DENIED as expected."
fi
echo ""

echo "[Layer 3 - DenyNonKMSEncryptionAlgorithm] Upload with SSE-S3 (AES256) -> Expected: AccessDenied"
if aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" --sse AES256 2>&1; then
  echo "FAIL: AES256 upload was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: AES256 upload was DENIED as expected."
fi
echo ""

echo "[Layer 4 - DenyWrongKMSKeyId] Upload with wrong CMK (docdigitize-ddb instead of docdigitize-s3) -> Expected: AccessDenied"
if aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" \
  --sse aws:kms --sse-kms-key-id "$DDB_KEY_ARN" 2>&1; then
  echo "FAIL: Upload with wrong KMS CMK was unexpectedly allowed!" >&2
  exit 1
else
  echo "PASS: Upload with wrong KMS CMK was DENIED as expected."
fi
echo ""

echo "[Control - Valid Upload] Upload over HTTPS with SSE-KMS + S3 CMK -> Expected: SUCCESS + BucketKey=True"
aws s3 cp "$TEST_FILE" "s3://${BUCKET}/${TEST_KEY}" \
  --sse aws:kms --sse-kms-key-id "$S3_KEY_ARN"

aws s3api head-object --bucket "$BUCKET" --key "$TEST_KEY" \
  --query '{SSE:ServerSideEncryption,KMSKey:SSEKMSKeyId,BucketKey:BucketKeyEnabled}' --output table

aws s3 rm "s3://${BUCKET}/${TEST_KEY}" >/dev/null
echo "PASS: All 4 Deny layers + 1 valid SSE-KMS control check succeeded!"
