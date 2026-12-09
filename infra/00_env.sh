#!/usr/bin/env bash
# Shared environment variables and helpers for DocDigitize-Textract (Solo Project)
# Usage: source infra/00_env.sh

# Prevent Git Bash on Windows (MSYS2) from mangling AWS CLI paths like /aws/lambda/...
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL="*"

# Load optional local overrides (gitignored) so personal MSSV/email stay out of Git
if [ -f "infra/.env.local" ]; then
  # shellcheck disable=SC1091
  source "infra/.env.local"
fi

export AWS_REGION="${AWS_REGION:-us-east-1}"
export AWS_DEFAULT_REGION="$AWS_REGION"
export PROJECT="${PROJECT:-DocDigitize-Textract}"
# Solo student MSSV tag (override via infra/.env.local or env var OWNER)
export OWNER="${OWNER:-24110246}"
export ALERT_EMAIL="${ALERT_EMAIL:-24110246@student.hcmute.edu.vn}"

export TABLE="${TABLE:-Documents}"
export TOPIC="${TOPIC:-textract-manual-review}"

# Cross-platform Python executable detection (prefers local .venv, then python3, then python)
if [ -x ".venv/Scripts/python.exe" ]; then
  export PYTHON_BIN=".venv/Scripts/python.exe"
elif [ -x ".venv/bin/python" ]; then
  export PYTHON_BIN=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1 && python3 -c "import sys" >/dev/null 2>&1; then
  export PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1 && python -c "import sys" >/dev/null 2>&1; then
  export PYTHON_BIN="python"
else
  echo "ERROR: Python 3 is required but was not found in PATH." >&2
  return 1 2>/dev/null || exit 1
fi

# Resolve AWS Account ID when credentials are configured
if [ -z "${ACCOUNT_ID:-}" ]; then
  ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null || true)
  export ACCOUNT_ID
fi

if [ -n "${ACCOUNT_ID:-}" ]; then
  export LAB_ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/LabRole"
  if [ ! -f "infra/.bucket_name" ]; then
    SUFFIX=$("$PYTHON_BIN" -c "import time; print(str(int(time.time()))[-4:])")
    echo "docdigitize-${ACCOUNT_ID}-${SUFFIX}" > "infra/.bucket_name"
  fi
  export BUCKET
  BUCKET=$(tr -d '\r\n' < "infra/.bucket_name")
fi

require_aws_session() {
  if ! command -v aws >/dev/null 2>&1; then
    echo "ERROR: AWS CLI ('aws') not found in PATH. Install AWS CLI v2 or run from AWS CloudShell." >&2
    exit 1
  fi
  if [ -z "${ACCOUNT_ID:-}" ]; then
    echo "ERROR: AWS credentials not active. Start AWS Academy Learner Lab and configure ~/.aws/credentials." >&2
    exit 1
  fi
  if [ "$OWNER" = "<MSSV>" ] || [ -z "$OWNER" ]; then
    echo "WARNING: OWNER is not set. Check infra/.env.local or export OWNER=24110246." >&2
  fi
}
