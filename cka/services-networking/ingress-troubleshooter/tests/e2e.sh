#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: ingress_analyzer.py on fixtures ==="

python3 ingress_analyzer.py tests/fixtures/working-ingress.yaml tests/fixtures/missing-service.yaml

# JSON output
output=$(python3 ingress_analyzer.py --json tests/fixtures/working-ingress.yaml 2>&1)
if ! echo "$output" | grep -q '"ingress":'; then
    echo "FAIL: JSON output should have ingress field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
