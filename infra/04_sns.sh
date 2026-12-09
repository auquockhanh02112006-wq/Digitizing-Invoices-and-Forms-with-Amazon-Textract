#!/usr/bin/env bash
# Step 4: Create SNS Topic for manual review alerts and subscribe email endpoint
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

if [ "$ALERT_EMAIL" = "<email-nhan-canh-bao>" ] || [ -z "$ALERT_EMAIL" ]; then
  echo "ERROR: Please set ALERT_EMAIL in infra/.env.local (or environment) before running 04_sns.sh." >&2
  exit 1
fi

TOPIC_ARN=$(aws sns create-topic --name "$TOPIC" \
  --tags Key=Project,Value="${PROJECT}" Key=Owner,Value="${OWNER}" \
  --query TopicArn --output text)

EXISTING_SUB=$(aws sns list-subscriptions-by-topic --topic-arn "$TOPIC_ARN" \
  --query "Subscriptions[?Endpoint=='${ALERT_EMAIL}'].SubscriptionArn" --output text)

if [ -n "$EXISTING_SUB" ] && [ "$EXISTING_SUB" != "None" ]; then
  echo "Email ${ALERT_EMAIL} already subscribed to ${TOPIC_ARN} (${EXISTING_SUB})."
else
  aws sns subscribe --topic-arn "$TOPIC_ARN" --protocol email --notification-endpoint "$ALERT_EMAIL" >/dev/null
  echo "Subscribed ${ALERT_EMAIL} to ${TOPIC_ARN}."
  echo "ACTION REQUIRED: Open inbox ${ALERT_EMAIL} and click 'Confirm subscription'!"
fi
