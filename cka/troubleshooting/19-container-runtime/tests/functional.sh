#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: runtime_troubleshooter.py ==="

# Test socket detection
result=$(python3 -c "
import runtime_troubleshooter as m
r = m.detect_runtime('/run/containerd/containerd.sock')
print(r['runtime'])
")
if [ "$result" != "containerd" ]; then
    echo "FAIL: should detect containerd"
    exit 1
fi

# Test error diagnosis
result=$(python3 -c "
import runtime_troubleshooter as m
d = m.diagnose_runtime_error('failed to create sandbox')
print(d['issue'])
")
if [ "$result" != "sandbox_failure" ]; then
    echo "FAIL: should diagnose sandbox failure"
    exit 1
fi

echo "PASS: analysis logic works correctly"
