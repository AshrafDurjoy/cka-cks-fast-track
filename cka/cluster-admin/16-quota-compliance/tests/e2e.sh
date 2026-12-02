#!/usr/bin/env bash
# E2E test: runs the checker on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: quota_compliance.py on fixtures ==="

python3 quota_compliance.py tests/fixtures/good-namespace.yaml tests/fixtures/warning-namespace.yaml || true

# JSON output
output=$(python3 quota_compliance.py --json tests/fixtures/warning-namespace.yaml 2>&1 || true)
if ! echo "$output" | grep -q '"severity":'; then
    echo "FAIL: JSON output should have findings"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
