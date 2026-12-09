#!/usr/bin/env bash
# Step 2: Create S3 Bucket with Block Public Access, Default SSE-KMS + Bucket Key, 4-Layer Deny Policy & Lifecycle
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)

if aws s3api head-bucket --bucket "$BUCKET" 2>/dev/null; then
  echo "S3 bucket ${BUCKET} already exists, updating security configuration..."
else
  echo "Creating S3 bucket ${BUCKET} in ${AWS_REGION}..."
  aws s3api create-bucket --bucket "$BUCKET" --region "$AWS_REGION"
fi

aws s3api put-bucket-tagging --bucket "$BUCKET" \
  --tagging "TagSet=[{Key=Project,Value=${PROJECT}},{Key=Owner,Value=${OWNER}}]"

aws s3api put-public-access-block --bucket "$BUCKET" \
  --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

aws s3api put-bucket-encryption --bucket "$BUCKET" \
  --server-side-encryption-configuration \
  "{\"Rules\":[{\"ApplyServerSideEncryptionByDefault\":{\"SSEAlgorithm\":\"aws:kms\",\"KMSMasterKeyID\":\"${S3_KEY_ARN}\"},\"BucketKeyEnabled\":true}]}"

sed -e "s#BUCKET#${BUCKET}#g" -e "s#KMS_KEY_ARN#${S3_KEY_ARN}#g" \
  infra/bucket-policy.json > infra/.rendered-bucket-policy.json
aws s3api put-bucket-policy --bucket "$BUCKET" --policy file://infra/.rendered-bucket-policy.json

# Lifecycle: expire incoming raw scans after 30d, CSV exports after 14d, abort incomplete multipart after 3d
aws s3api put-bucket-lifecycle-configuration --bucket "$BUCKET" --lifecycle-configuration '{
  "Rules":[
    {
      "ID":"expire-incoming-raw",
      "Status":"Enabled",
      "Filter":{"Prefix":"incoming/"},
      "Expiration":{"Days":30},
      "AbortIncompleteMultipartUpload":{"DaysAfterInitiation":3}
    },
    {
      "ID":"expire-csv-exports",
      "Status":"Enabled",
      "Filter":{"Prefix":"exports/"},
      "Expiration":{"Days":14}
    }
  ]
}'

echo "S3 bucket ready: s3://${BUCKET}"
echo "  CMK ARN   : ${S3_KEY_ARN}"
echo "  BucketKey : Enabled"
echo "  Lifecycle : incoming/ (30d), exports/ (14d)"
