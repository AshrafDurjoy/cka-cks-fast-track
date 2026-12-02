#!/usr/bin/env bash
# E2E test: runs the analyzer with demo data
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: etcd_health.py ==="

# Default run with demo data
python3 etcd_health.py

# JSON output
output=$(python3 etcd_health.py --json 2>&1)
if ! echo "$output" | grep -q '"issue":'; then
    echo "FAIL: JSON output should have issue field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
