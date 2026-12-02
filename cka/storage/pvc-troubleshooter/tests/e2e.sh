#!/usr/bin/env bash
# E2E test: runs the analyzer on fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: pvc_analyzer.py ==="

# Normal output
python3 pvc_analyzer.py tests/fixtures/matching-pv.yaml

# JSON output
output=$(python3 pvc_analyzer.py --json tests/fixtures/matching-pv.yaml 2>&1)
if ! echo "$output" | grep -q '"pvc":'; then
    echo "FAIL: JSON output should have pvc field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
