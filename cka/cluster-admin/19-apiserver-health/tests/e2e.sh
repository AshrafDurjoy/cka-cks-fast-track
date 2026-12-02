#!/usr/bin/env bash
# E2E test: runs the analyzer with demo data
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: apiserver_health.py ==="

# Normal output
python3 apiserver_health.py

# JSON output
output=$(python3 apiserver_health.py --json 2>&1)
if ! echo "$output" | grep -q '"endpoint":'; then
    echo "FAIL: JSON output should have endpoint field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
