#!/usr/bin/env bash
# Integration test: runs ckpt_model.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: ckpt_model.py ==="

# Run the module and check it produces output
output=$(python3 ckpt_model.py 2>&1)
if ! echo "$output" | grep -q "Cold start:"; then
    echo "FAIL: expected 'Cold start:' in output"
    exit 1
fi
if ! echo "$output" | grep -q "Restore:"; then
    echo "FAIL: expected 'Restore:' in output"
    exit 1
fi
if ! echo "$output" | grep -q "Speedup:"; then
    echo "FAIL: expected 'Speedup:' in output"
    exit 1
fi
if ! echo "$output" | grep -q "Break-even replicas:"; then
    echo "FAIL: expected 'Break-even replicas:' in output"
    exit 1
fi

echo "PASS: ckpt_model.py runs and produces expected output"
