#!/usr/bin/env bash

# ==============================
# OpenEnv Pre-Validation Script
# ==============================

set -euo pipefail

PING_URL="${1:-}"
REPO_DIR="${2:-.}"

if [ -z "$PING_URL" ]; then
  echo "❌ Usage: ./validate-submission.sh <HF_SPACE_URL> [repo_dir]"
  exit 1
fi

cd "$REPO_DIR"

echo "========================================"
echo "🚀 OpenEnv Submission Validation"
echo "========================================"
echo "Repo: $REPO_DIR"
echo "Ping URL: $PING_URL"
echo ""

# ==============================
# STEP 1: Check HF Space
# ==============================

echo "🔍 Step 1: Checking HF Space (/reset)..."

HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
  -H "Content-Type: application/json" \
  -d '{}' \
  "$PING_URL/reset" || echo "000")

if [ "$HTTP_CODE" == "200" ]; then
  echo "✅ Space is live!"
else
  echo "❌ Space failed (HTTP $HTTP_CODE)"
  echo "👉 Fix: deploy your space first using: openenv push"
  exit 1
fi

# ==============================
# STEP 2: Docker Build
# ==============================

echo ""
echo "🔍 Step 2: Docker build..."

if [ -f "Dockerfile" ]; then
  DOCKER_PATH="."
elif [ -f "server/Dockerfile" ]; then
  DOCKER_PATH="server"
else
  echo "❌ No Dockerfile found"
  exit 1
fi

echo "Using Dockerfile at: $DOCKER_PATH"

if docker build -t test-env "$DOCKER_PATH" > build.log 2>&1; then
  echo "✅ Docker build success"
else
  echo "❌ Docker build failed"
  tail -20 build.log
  exit 1
fi

# ==============================
# STEP 3: OpenEnv Validate
# ==============================

echo ""
echo "🔍 Step 3: openenv validate..."

if ! command -v openenv &> /dev/null; then
  echo "❌ openenv not installed"
  echo "👉 pip install openenv-core"
  exit 1
fi

if openenv validate > validate.log 2>&1; then
  echo "✅ openenv validation passed"
else
  echo "❌ openenv validation failed"
  cat validate.log
  exit 1
fi

# ==============================
# FINAL SUCCESS
# ==============================

echo ""
echo "========================================"
echo "🎉 ALL CHECKS PASSED"
echo "💯 Ready for submission!"
echo "========================================"
