#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: netpol_analyzer.py on fixtures ==="

python3 netpol_analyzer.py tests/fixtures/good-policies.yaml tests/fixtures/broken-policy.yaml

# JSON output
output=$(python3 netpol_analyzer.py --json tests/fixtures/good-policies.yaml 2>&1)
if ! echo "$output" | grep -q '"total": 2'; then
    echo "FAIL: JSON output should show 2 policies"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
