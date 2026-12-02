#!/usr/bin/env bash
# E2E test: runs the analyzer on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: pending_analyzer.py on fixtures ==="

python3 pending_analyzer.py tests/fixtures/insufficient-cpu.yaml tests/fixtures/node-selector.yaml

# JSON output
output=$(python3 pending_analyzer.py --json tests/fixtures/insufficient-cpu.yaml 2>&1)
if ! echo "$output" | grep -q '"reason":'; then
    echo "FAIL: JSON output should have reason"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
