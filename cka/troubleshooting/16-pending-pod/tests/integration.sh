#!/usr/bin/env bash
# Integration test: runs pending_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: pending_analyzer.py ==="

output=$(python3 pending_analyzer.py tests/fixtures/insufficient-cpu.yaml 2>&1)
if ! echo "$output" | grep -q "insufficient_resources"; then
    echo "FAIL: should detect insufficient resources"
    echo "$output"
    exit 1
fi

output=$(python3 pending_analyzer.py tests/fixtures/node-selector.yaml 2>&1)
if ! echo "$output" | grep -q "node_selector"; then
    echo "FAIL: should detect node selector mismatch"
    echo "$output"
    exit 1
fi

echo "PASS: pending_analyzer.py runs and produces expected output"
