#!/usr/bin/env bash
# Step 1: Create 2 separate Customer-Managed KMS Keys (S3 & DynamoDB) with auto-rotation & LabRole policy
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

sed "s/<ACCOUNT_ID>/${ACCOUNT_ID}/g" infra/key-policy.json > infra/.rendered-key-policy.json

for NAME in s3 ddb; do
  ALIAS="alias/docdigitize-${NAME}"
  EXISTING_ID=$(aws kms describe-key --key-id "$ALIAS" --query 'KeyMetadata.KeyId' --output text 2>/dev/null || true)

  if [ -n "$EXISTING_ID" ] && [ "$EXISTING_ID" != "None" ]; then
    echo "KMS alias ${ALIAS} already exists (KeyId=${EXISTING_ID}), updating rotation & key policy..."
    KEY_ID="$EXISTING_ID"
  else
    echo "Creating Customer-Managed KMS Key for ${NAME} (${ALIAS})..."
    KEY_ID=$(aws kms create-key \
      --description "DocDigitize ${NAME} Customer-Managed Key" \
      --tags TagKey=Project,TagValue="${PROJECT}" TagKey=Owner,TagValue="${OWNER}" \
      --query KeyMetadata.KeyId --output text)
    aws kms create-alias --alias-name "$ALIAS" --target-key-id "$KEY_ID"
  fi

  aws kms enable-key-rotation --key-id "$KEY_ID"
  aws kms put-key-policy --key-id "$KEY_ID" --policy-name default \
    --policy file://infra/.rendered-key-policy.json

  KEY_ARN=$(aws kms describe-key --key-id "$KEY_ID" --query KeyMetadata.Arn --output text)
  ROT_STATUS=$(aws kms get-key-rotation-status --key-id "$KEY_ID" --query KeyRotationEnabled --output text)
  echo "  Ready: ${ALIAS} -> ${KEY_ARN} (KeyRotationEnabled=${ROT_STATUS})"
done
