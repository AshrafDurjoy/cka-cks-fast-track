#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: hpa_analyzer.py on fixtures ==="

python3 hpa_analyzer.py tests/fixtures/good-hpa.yaml tests/fixtures/default-hpa.yaml

# JSON output
output=$(python3 hpa_analyzer.py --json tests/fixtures/good-hpa.yaml 2>&1)
if ! echo "$output" | grep -q '"total": 1'; then
    echo "FAIL: JSON output should show 1 HPA"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
