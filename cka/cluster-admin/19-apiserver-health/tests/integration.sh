#!/usr/bin/env bash
# Integration test: runs apiserver_health.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: apiserver_health.py ==="

# Test endpoint selection
output=$(python3 apiserver_health.py --endpoint livez 2>&1)
if ! echo "$output" | grep -qi "livez"; then
    echo "FAIL: should show livez endpoint"
    echo "$output"
    exit 1
fi

output=$(python3 apiserver_health.py --endpoint readyz 2>&1)
if ! echo "$output" | grep -qi "readyz"; then
    echo "FAIL: should show readyz endpoint"
    echo "$output"
    exit 1
fi

echo "PASS: apiserver_health.py runs correctly"
