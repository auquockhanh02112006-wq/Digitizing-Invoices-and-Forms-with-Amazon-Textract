#!/usr/bin/env bash
# Cleanly tear down all AWS resources in dependency order.
# Pass --delete-kms ONLY after final demo/report submission to schedule 7-day KMS crypto-shredding.
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

DELETE_KMS="${1:-}"
TOPIC_ARN=$(aws sns list-topics --query "Topics[?contains(TopicArn,'${TOPIC}')].TopicArn" --output text 2>/dev/null || true)

echo "=== Cleaning up DocDigitize-Textract resources (UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="

if [ -n "${BUCKET:-}" ]; then
  aws s3api delete-bucket-notification-configuration --bucket "$BUCKET" 2>/dev/null || true
fi

aws lambda delete-function --function-name docdigitize-process-document 2>/dev/null || true
aws lambda delete-function --function-name docdigitize-export-csv 2>/dev/null || true

if [ -n "${BUCKET:-}" ]; then
  aws s3 rm "s3://${BUCKET}" --recursive 2>/dev/null || true
  aws s3api delete-bucket --bucket "$BUCKET" 2>/dev/null || true
fi

if aws dynamodb delete-table --table-name "$TABLE" >/dev/null 2>&1; then
  echo "  Waiting for DynamoDB table '${TABLE}' to finish deleting..."
  aws dynamodb wait table-not-exists --table-name "$TABLE" 2>/dev/null || true
fi
if aws dynamodb delete-table --table-name "${TABLE}-restored" >/dev/null 2>&1; then
  echo "  Waiting for DynamoDB table '${TABLE}-restored' to finish deleting..."
  aws dynamodb wait table-not-exists --table-name "${TABLE}-restored" 2>/dev/null || true
fi

aws cloudwatch delete-alarms --alarm-names "${PROJECT}-FailedDocuments" "${PROJECT}-HighManualReviewRate" 2>/dev/null || true
aws cloudwatch delete-dashboards --dashboard-names "${PROJECT}-Dashboard" 2>/dev/null || true

aws logs delete-log-group --log-group-name "/aws/lambda/docdigitize-process-document" 2>/dev/null || true
aws logs delete-log-group --log-group-name "/aws/lambda/docdigitize-export-csv" 2>/dev/null || true

if [ -n "$TOPIC_ARN" ] && [ "$TOPIC_ARN" != "None" ]; then
  aws sns delete-topic --topic-arn "$TOPIC_ARN" 2>/dev/null || true
fi

if [ "$DELETE_KMS" = "--delete-kms" ]; then
  echo "Scheduling 7-day KMS key deletion (Crypto-Shredding)..."
  for K in s3 ddb; do
    KID=$(aws kms describe-key --key-id "alias/docdigitize-${K}" --query KeyMetadata.KeyId --output text 2>/dev/null || true)
    if [ -n "$KID" ] && [ "$KID" != "None" ]; then
      aws kms schedule-key-deletion --key-id "$KID" --pending-window-in-days 7 >/dev/null || true
      echo "  Scheduled deletion for alias/docdigitize-${K} (${KID}) in 7 days."
    fi
  done
else
  echo "NOTE: KMS keys were kept intact. Re-run with 'bash infra/cleanup.sh --delete-kms' after demo/report submission."
fi

rm -f infra/.bucket_name infra/.rendered-*.json lambda/*.zip
echo "=== Cleanup complete! ==="
