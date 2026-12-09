#!/usr/bin/env bash
# Week 1 Smoke Test: Verify Learner Lab credentials, Region, LabRole, KMS, and Textract permissions
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

echo "=== AWS Academy Learner Lab Smoke Test ==="
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region   : ${AWS_REGION}"
echo "Project  : ${PROJECT}"
echo "Owner    : ${OWNER}"
echo "Bucket   : ${BUCKET}"
echo ""

echo "[1/4] Checking caller identity..."
aws sts get-caller-identity --output table

echo "[2/4] Checking KMS permissions (list-aliases)..."
aws kms list-aliases --limit 5 --query 'Aliases[].AliasName' --output text >/dev/null
echo "  OK: KMS API reachable."

echo "[3/4] Checking DynamoDB & S3 permissions..."
aws dynamodb list-tables --output text >/dev/null
aws s3 ls >/dev/null
echo "  OK: DynamoDB & S3 APIs reachable."

echo "[4/4] Checking Amazon Textract permissions..."
if [ -f "samples/invoice/INV_001.jpg" ]; then
  "$PYTHON_BIN" -c "
import boto3, os
client = boto3.client('textract', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
with open('samples/invoice/INV_001.jpg', 'rb') as f:
    resp = client.detect_document_text(Document={'Bytes': f.read()})
print(f\"  OK: Textract DetectDocumentText succeeded ({len(resp.get('Blocks', []))} blocks detected on INV_001.jpg).\")
"
else
  echo "  SKIP: samples/invoice/INV_001.jpg not found yet. Run '$PYTHON_BIN eval/generate_samples.py' first to test Textract."
fi

echo ""
echo "=== Smoke test completed successfully! ==="
