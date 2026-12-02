#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: svc_endpoint_analyzer.py on fixtures ==="

python3 svc_endpoint_analyzer.py tests/fixtures/selector-mismatch.yaml tests/fixtures/working-service.yaml

# JSON output
output=$(python3 svc_endpoint_analyzer.py --json tests/fixtures/working-service.yaml 2>&1)
if ! echo "$output" | grep -q '"issue":'; then
    echo "FAIL: JSON output should have issue"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
