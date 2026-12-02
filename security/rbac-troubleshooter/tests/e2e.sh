#!/usr/bin/env bash
# E2E test: runs the analyzer on fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: rbac_analyzer.py ==="

# Normal output
python3 rbac_analyzer.py --subject User:alice --verb get --resource pods tests/fixtures/pod-reader.yaml

# JSON output
output=$(python3 rbac_analyzer.py --json --subject User:alice --verb get --resource pods tests/fixtures/pod-reader.yaml 2>&1)
if ! echo "$output" | grep -q '"allowed":'; then
    echo "FAIL: JSON output should have allowed field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
