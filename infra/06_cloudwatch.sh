#!/usr/bin/env bash
# Step 6: Create CloudWatch Dashboard (with Metric Math) & Alarms for Quality Monitoring
set -euo pipefail

# shellcheck disable=SC1091
source infra/00_env.sh
require_aws_session

TOPIC_ARN=$(aws sns list-topics --query "Topics[?contains(TopicArn,'${TOPIC}')].TopicArn" --output text)
if [ -z "$TOPIC_ARN" ] || [ "$TOPIC_ARN" = "None" ]; then
  echo "ERROR: SNS topic '${TOPIC}' not found. Run infra/04_sns.sh first." >&2
  exit 1
fi

DASHBOARD_NAME="${PROJECT}-Dashboard"

cat > infra/.rendered-dashboard.json <<EOF
{
  "widgets": [
    {
      "type": "metric",
      "x": 0,
      "y": 0,
      "width": 12,
      "height": 6,
      "properties": {
        "title": "Manual Review Rate (%)",
        "region": "${AWS_REGION}",
        "view": "timeSeries",
        "stacked": false,
        "yAxis": { "left": { "min": 0, "max": 100 } },
        "annotations": {
          "horizontal": [
            { "label": "Alert Threshold (35%)", "value": 35, "color": "#d62728" }
          ]
        },
        "metrics": [
          [ "DocDigitize", "DocumentsNeedsReview", { "id": "m_review", "stat": "Sum", "period": 300, "visible": false } ],
          [ "DocDigitize", "DocumentsProcessed", { "id": "m_total", "stat": "Sum", "period": 300, "visible": false } ],
          [ { "expression": "100 * (m_review / FILL(m_total, 1))", "label": "Manual Review Rate (%)", "id": "e_rate", "color": "#ff7f0e" } ]
        ]
      }
    },
    {
      "type": "metric",
      "x": 12,
      "y": 0,
      "width": 12,
      "height": 6,
      "properties": {
        "title": "Document Processing Volume & Quality Outcomes",
        "region": "${AWS_REGION}",
        "view": "timeSeries",
        "stacked": false,
        "metrics": [
          [ "DocDigitize", "DocumentsProcessed", { "stat": "Sum", "period": 300, "label": "Processed", "color": "#2ca02c" } ],
          [ "DocDigitize", "DocumentsNeedsReview", { "stat": "Sum", "period": 300, "label": "Needs Review", "color": "#ff7f0e" } ],
          [ "DocDigitize", "DocumentsFailed", { "stat": "Sum", "period": 300, "label": "Failed", "color": "#d62728" } ]
        ]
      }
    },
    {
      "type": "metric",
      "x": 0,
      "y": 6,
      "width": 12,
      "height": 6,
      "properties": {
        "title": "Average OCR Confidence by Document Type (%)",
        "region": "${AWS_REGION}",
        "view": "timeSeries",
        "stacked": false,
        "yAxis": { "left": { "min": 0, "max": 100 } },
        "annotations": {
          "horizontal": [
            { "label": "Quality Gate Avg Threshold (90%)", "value": 90, "color": "#1f77b4" }
          ]
        },
        "metrics": [
          [ "DocDigitize", "AvgConfidence", "DocType", "invoice", { "stat": "Average", "period": 300, "label": "Invoice" } ],
          [ "DocDigitize", "AvgConfidence", "DocType", "receipt", { "stat": "Average", "period": 300, "label": "Receipt" } ],
          [ "DocDigitize", "AvgConfidence", "DocType", "form", { "stat": "Average", "period": 300, "label": "Form" } ]
        ]
      }
    },
    {
      "type": "metric",
      "x": 12,
      "y": 6,
      "width": 12,
      "height": 6,
      "properties": {
        "title": "Lambda Health (process-document)",
        "region": "${AWS_REGION}",
        "view": "timeSeries",
        "stacked": false,
        "metrics": [
          [ "AWS/Lambda", "Invocations", "FunctionName", "docdigitize-process-document", { "stat": "Sum", "period": 300 } ],
          [ "AWS/Lambda", "Errors", "FunctionName", "docdigitize-process-document", { "stat": "Sum", "period": 300, "color": "#d62728" } ],
          [ "AWS/Lambda", "Duration", "FunctionName", "docdigitize-process-document", { "stat": "Average", "period": 300, "yAxis": "right" } ]
        ]
      }
    }
  ]
}
EOF

aws cloudwatch put-dashboard \
  --dashboard-name "$DASHBOARD_NAME" \
  --dashboard-body file://infra/.rendered-dashboard.json >/dev/null

# Alarm 1: Any document processing failure
aws cloudwatch put-metric-alarm \
  --alarm-name "${PROJECT}-FailedDocuments" \
  --alarm-description "Alert when one or more documents fail Textract/pipeline processing" \
  --namespace "DocDigitize" \
  --metric-name "DocumentsFailed" \
  --statistic "Sum" \
  --period 300 \
  --evaluation-periods 1 \
  --threshold 1 \
  --comparison-operator "GreaterThanOrEqualToThreshold" \
  --treat-missing-data "notBreaching" \
  --alarm-actions "$TOPIC_ARN" \
  --tags Key=Project,Value="${PROJECT}" Key=Owner,Value="${OWNER}"

# Alarm 2: Manual Review Rate exceeds 35% (Metric Math)
cat > infra/.rendered-review-alarm-metrics.json <<EOF
[
  {
    "Id": "m_review",
    "MetricStat": {
      "Metric": { "Namespace": "DocDigitize", "MetricName": "DocumentsNeedsReview" },
      "Period": 300,
      "Stat": "Sum"
    },
    "ReturnData": false
  },
  {
    "Id": "m_total",
    "MetricStat": {
      "Metric": { "Namespace": "DocDigitize", "MetricName": "DocumentsProcessed" },
      "Period": 300,
      "Stat": "Sum"
    },
    "ReturnData": false
  },
  {
    "Id": "e_rate",
    "Expression": "100 * (m_review / FILL(m_total, 1))",
    "Label": "ManualReviewRatePct",
    "ReturnData": true
  }
]
EOF

aws cloudwatch put-metric-alarm \
  --alarm-name "${PROJECT}-HighManualReviewRate" \
  --alarm-description "Alert when manual review proportion exceeds 35% in a 5-minute window" \
  --metrics file://infra/.rendered-review-alarm-metrics.json \
  --evaluation-periods 1 \
  --threshold 35 \
  --comparison-operator "GreaterThanThreshold" \
  --treat-missing-data "notBreaching" \
  --alarm-actions "$TOPIC_ARN" \
  --tags Key=Project,Value="${PROJECT}" Key=Owner,Value="${OWNER}"

echo "CloudWatch monitoring deployed!"
echo "  Dashboard : ${DASHBOARD_NAME}"
echo "  Alarm 1   : ${PROJECT}-FailedDocuments (DocumentsFailed >= 1)"
echo "  Alarm 2   : ${PROJECT}-HighManualReviewRate (ReviewRate > 35%)"
