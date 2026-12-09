#!/usr/bin/env bash
# Step 5: Package and deploy 2 Lambda functions (process-document & export-csv) + S3 Trigger + Log Retention
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

S3_KEY_ARN=$(aws kms describe-key --key-id alias/docdigitize-s3 --query KeyMetadata.Arn --output text)
TOPIC_ARN=$(aws sns list-topics --query "Topics[?contains(TopicArn,'${TOPIC}')].TopicArn" --output text)

if [ -z "$TOPIC_ARN" ] || [ "$TOPIC_ARN" = "None" ]; then
  echo "ERROR: SNS topic '${TOPIC}' not found. Run infra/04_sns.sh first." >&2
  exit 1
fi

echo "Packaging Lambda zip archives with ${PYTHON_BIN}..."
"$PYTHON_BIN" -c "import zipfile; z=zipfile.ZipFile('lambda/process_document.zip','w',zipfile.ZIP_DEFLATED); z.write('lambda/process_document/app.py','app.py'); z.close()"
"$PYTHON_BIN" -c "import zipfile; z=zipfile.ZipFile('lambda/export_csv.zip','w',zipfile.ZIP_DEFLATED); z.write('lambda/export_csv/app.py','app.py'); z.close()"

deploy_lambda() {
  local FN_NAME="$1"
  local ZIP_PATH="$2"
  local ENV_VARS="$3"

  if aws lambda get-function --function-name "$FN_NAME" >/dev/null 2>&1; then
    echo "Updating existing Lambda function ${FN_NAME}..."
    aws lambda update-function-code --function-name "$FN_NAME" \
      --zip-file "fileb://${ZIP_PATH}" >/dev/null
    aws lambda wait function-updated --function-name "$FN_NAME"
    aws lambda update-function-configuration --function-name "$FN_NAME" \
      --runtime python3.12 --handler app.handler --role "$LAB_ROLE_ARN" \
      --timeout 60 --memory-size 256 --environment "$ENV_VARS" >/dev/null
    aws lambda wait function-updated --function-name "$FN_NAME"
  else
    echo "Creating Lambda function ${FN_NAME}..."
    aws lambda create-function --function-name "$FN_NAME" \
      --runtime python3.12 --handler app.handler --role "$LAB_ROLE_ARN" \
      --timeout 60 --memory-size 256 --zip-file "fileb://${ZIP_PATH}" \
      --environment "$ENV_VARS" \
      --tags "Project=${PROJECT},Owner=${OWNER}" >/dev/null
    aws lambda wait function-active-v2 --function-name "$FN_NAME"
  fi
}

deploy_lambda \
  "docdigitize-process-document" \
  "lambda/process_document.zip" \
  "Variables={TABLE_NAME=${TABLE},ALERT_TOPIC_ARN=${TOPIC_ARN},AVG_CONF_THRESHOLD=90.0,FIELD_CONF_THRESHOLD=82.0,RETENTION_DAYS=90}"

deploy_lambda \
  "docdigitize-export-csv" \
  "lambda/export_csv.zip" \
  "Variables={TABLE_NAME=${TABLE},BUCKET=${BUCKET},KMS_KEY_ARN=${S3_KEY_ARN}}"

PROC_ARN=$(aws lambda get-function --function-name docdigitize-process-document --query Configuration.FunctionArn --output text)

# Idempotent S3 invoke permission
aws lambda remove-permission --function-name docdigitize-process-document --statement-id s3invoke 2>/dev/null || true
aws lambda add-permission --function-name docdigitize-process-document \
  --statement-id s3invoke --action lambda:InvokeFunction --principal s3.amazonaws.com \
  --source-arn "arn:aws:s3:::${BUCKET}" --source-account "$ACCOUNT_ID" >/dev/null

sleep 3

aws s3api put-bucket-notification-configuration --bucket "$BUCKET" --notification-configuration "{
  \"LambdaFunctionConfigurations\":[{
    \"Id\":\"DocDigitizeIncomingTrigger\",
    \"LambdaFunctionArn\":\"${PROC_ARN}\",
    \"Events\":[\"s3:ObjectCreated:*\"],
    \"Filter\":{\"Key\":{\"FilterRules\":[{\"Name\":\"prefix\",\"Value\":\"incoming/\"}]}}
  }]
}"

for FN in docdigitize-process-document docdigitize-export-csv; do
  aws logs create-log-group --log-group-name "/aws/lambda/${FN}" 2>/dev/null || true
  aws logs put-retention-policy --log-group-name "/aws/lambda/${FN}" --retention-in-days 14
done

echo "Lambda deployment complete!"
echo "  Process Lambda : ${PROC_ARN}"
echo "  S3 Trigger     : s3://${BUCKET}/incoming/* -> docdigitize-process-document"
echo "  Log Retention  : 14 days"
