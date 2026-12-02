#!/usr/bin/env bash
# Integration test: runs runtime_troubleshooter.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: runtime_troubleshooter.py ==="

# Test runtime detection
output=$(python3 runtime_troubleshooter.py 2>&1)
if ! echo "$output" | grep -qi "containerd"; then
    echo "FAIL: should detect containerd"
    echo "$output"
    exit 1
fi

# Test error diagnosis
output=$(python3 runtime_troubleshooter.py --error "CRI v1 runtime API is not implemented" 2>&1)
if ! echo "$output" | grep -qi "cri"; then
    echo "FAIL: should diagnose CRI error"
    echo "$output"
    exit 1
fi

echo "PASS: runtime_troubleshooter.py runs correctly"
