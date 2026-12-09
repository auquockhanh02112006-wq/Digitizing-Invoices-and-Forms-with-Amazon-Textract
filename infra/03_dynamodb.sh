#!/usr/bin/env bash
# Step 3: Create DynamoDB Table 'Documents' with CMK, GSI status-processed_at-index, PITR & TTL
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

DDB_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-ddb --query KeyMetadata.Arn --output text)

if aws dynamodb describe-table --table-name "$TABLE" >/dev/null 2>&1; then
  echo "DynamoDB table ${TABLE} already exists, ensuring PITR and TTL are enabled..."
else
  echo "Creating DynamoDB table ${TABLE} encrypted with ${DDB_KEY_ARN}..."
  aws dynamodb create-table --table-name "$TABLE" \
    --attribute-definitions \
      AttributeName=doc_id,AttributeType=S \
      AttributeName=status,AttributeType=S \
      AttributeName=processed_at,AttributeType=S \
    --key-schema AttributeName=doc_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId="$DDB_KEY_ARN" \
    --global-secondary-indexes \
      'IndexName=status-processed_at-index,KeySchema=[{AttributeName=status,KeyType=HASH},{AttributeName=processed_at,KeyType=RANGE}],Projection={ProjectionType=ALL}' \
    --tags Key=Project,Value="${PROJECT}" Key=Owner,Value="${OWNER}"

  echo "Waiting for DynamoDB table ${TABLE} to become ACTIVE..."
  aws dynamodb wait table-exists --table-name "$TABLE"
fi

aws dynamodb update-continuous-backups --table-name "$TABLE" \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true >/dev/null

TTL_STATUS=$(aws dynamodb describe-time-to-live --table-name "$TABLE" \
  --query 'TimeToLiveDescription.TimeToLiveStatus' --output text 2>/dev/null || echo "DISABLED")
if [ "$TTL_STATUS" != "ENABLED" ] && [ "$TTL_STATUS" != "ENABLING" ]; then
  aws dynamodb update-time-to-live --table-name "$TABLE" \
    --time-to-live-specification Enabled=true,AttributeName=expires_at >/dev/null
fi

echo "DynamoDB table ready: ${TABLE}"
echo "  CMK ARN : ${DDB_KEY_ARN}"
echo "  GSI     : status-processed_at-index"
echo "  PITR    : Enabled"
echo "  TTL     : expires_at (Enabled)"
