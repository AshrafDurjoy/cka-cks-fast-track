#!/usr/bin/env bash
# Integration test: runs scheduler_troubleshooter.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: scheduler_troubleshooter.py ==="

# Test message parsing
output=$(python3 scheduler_troubleshooter.py --message "0/3 nodes are available: 3 Insufficient cpu" 2>&1)
if ! echo "$output" | grep -qi "resource"; then
    echo "FAIL: should identify resource issue"
    echo "$output"
    exit 1
fi

output=$(python3 scheduler_troubleshooter.py --message "0/2 nodes are available: 2 had taints" 2>&1)
if ! echo "$output" | grep -qi "taint"; then
    echo "FAIL: should identify taint issue"
    echo "$output"
    exit 1
fi

echo "PASS: scheduler_troubleshooter.py runs correctly"
