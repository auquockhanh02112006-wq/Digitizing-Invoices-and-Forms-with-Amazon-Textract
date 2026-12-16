#!/usr/bin/env bash
# Week 1 Foundation Verification: 2 KMS CMKs, S3 (4-layer policy + BucketKey), DynamoDB (PITR + TTL), SNS
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

echo "=== Week 1 Foundation Infrastructure Verification ==="
echo "UTC Time : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Region   : ${AWS_REGION}"
echo "Project  : ${PROJECT} | Owner: ${OWNER}"
aws sts get-caller-identity --output table
echo ""

echo "[1/4] KMS Customer-Managed Keys (Blast-Radius Isolation & Rotation):"
for ALIAS in alias/docdigitize-s3 alias/docdigitize-ddb; do
  KID=$(aws kms describe-key --key-id "$ALIAS" --query 'KeyMetadata.KeyId' --output text)
  STATE=$(aws kms describe-key --key-id "$KID" --query 'KeyMetadata.KeyState' --output text)
  ROT=$(aws kms get-key-rotation-status --key-id "$KID" --query 'KeyRotationEnabled' --output text)
  TAGS=$(aws kms list-resource-tags --key-id "$KID" --query 'Tags[*].[TagKey,TagValue]' --output text | tr '\n' ' ')
  echo "  ${ALIAS} -> KeyId=${KID} | State=${STATE} | AutoRotation=${ROT} | Tags: ${TAGS}"
done
echo ""

echo "[2/4] S3 Bucket (${BUCKET}) Security & Lifecycle:"
PAB=$(aws s3api get-public-access-block --bucket "$BUCKET" --query 'PublicAccessBlockConfiguration' --output json | tr -d '\n ')
ENC=$(aws s3api get-bucket-encryption --bucket "$BUCKET" --query 'ServerSideEncryptionConfiguration.Rules[0].{SSE:ApplyServerSideEncryptionByDefault.SSEAlgorithm,BucketKey:BucketKeyEnabled}' --output json | tr -d '\n ')
SIDS=$(aws s3api get-bucket-policy --bucket "$BUCKET" --query Policy --output text | "$PYTHON_BIN" -c "import sys,json; p=json.load(sys.stdin); print(', '.join(s.get('Sid','') for s in p.get('Statement',[])))")
LC=$(aws s3api get-bucket-lifecycle-configuration --bucket "$BUCKET" --query 'Rules[*].[ID,Expiration.Days]' --output text | tr '\n' '; ')
echo "  PublicAccessBlock : ${PAB}"
echo "  DefaultEncryption : ${ENC}"
echo "  BucketPolicy Sids : ${SIDS}"
echo "  Lifecycle Rules   : ${LC}"
echo ""

echo "[3/4] DynamoDB Table (${TABLE}) Encryption, GSI, PITR & TTL:"
aws dynamodb describe-table --table-name "$TABLE" \
  --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,GSI:GlobalSecondaryIndexes[0].IndexName,SSE:SSEDescription.SSEType,KMSKey:SSEDescription.KMSMasterKeyArn}' \
  --output table
PITR=$(aws dynamodb describe-continuous-backups --table-name "$TABLE" --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.PointInTimeRecoveryStatus' --output text)
TTL=$(aws dynamodb describe-time-to-live --table-name "$TABLE" --query 'TimeToLiveDescription.{Status:TimeToLiveStatus,Attr:AttributeName}' --output json | tr -d '\n ')
echo "  PITR=${PITR} | TTL=${TTL}"
echo ""

echo "[4/4] SNS Topic (${TOPIC}) & Subscription:"
TOPIC_ARN=$(aws sns list-topics --query "Topics[?contains(TopicArn,'${TOPIC}')].TopicArn" --output text)
echo "  TopicArn : ${TOPIC_ARN}"
aws sns list-subscriptions-by-topic --topic-arn "$TOPIC_ARN" \
  --query 'Subscriptions[*].{Protocol:Protocol,Endpoint:Endpoint,SubArn:SubscriptionArn}' --output table
echo "=== Week 1 Foundation Verified Successfully ==="
