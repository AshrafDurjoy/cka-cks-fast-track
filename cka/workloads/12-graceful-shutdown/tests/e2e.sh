#!/usr/bin/env bash
# E2E test: runs the checker on real YAML files in this scenario
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: shutdown_check.py on scenario files ==="

# Check both fixtures
python3 shutdown_check.py tests/fixtures/broken-deployment.yaml tests/fixtures/good-deployment.yaml

# Verify exit code is 0 for good deployment alone
if ! python3 shutdown_check.py tests/fixtures/good-deployment.yaml; then
    echo "FAIL: good deployment should exit 0"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
