#!/usr/bin/env bash
# Integration test: runs cert_troubleshooter.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: cert_troubleshooter.py ==="

# Test days check
output=$(python3 cert_troubleshooter.py --days 5 2>&1)
if ! echo "$output" | grep -qi "critical"; then
    echo "FAIL: 5 days should be critical"
    echo "$output"
    exit 1
fi

output=$(python3 cert_troubleshooter.py --days 100 2>&1)
if ! echo "$output" | grep -qi "valid"; then
    echo "FAIL: 100 days should be valid"
    echo "$output"
    exit 1
fi

echo "PASS: cert_troubleshooter.py runs correctly"
