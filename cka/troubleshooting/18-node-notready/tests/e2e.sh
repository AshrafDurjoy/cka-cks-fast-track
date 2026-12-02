#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: node_notready_analyzer.py on fixtures ==="

python3 node_notready_analyzer.py tests/fixtures/memory-pressure.yaml tests/fixtures/ready-node.yaml

# JSON output
output=$(python3 node_notready_analyzer.py --json tests/fixtures/memory-pressure.yaml 2>&1)
if ! echo "$output" | grep -q '"issue":'; then
    echo "FAIL: JSON output should have issue"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
