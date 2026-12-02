#!/usr/bin/env bash
# Integration test: runs node_notready_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: node_notready_analyzer.py ==="

output=$(python3 node_notready_analyzer.py tests/fixtures/memory-pressure.yaml 2>&1)
if ! echo "$output" | grep -q "resource_pressure"; then
    echo "FAIL: should detect memory pressure"
    echo "$output"
    exit 1
fi

output=$(python3 node_notready_analyzer.py tests/fixtures/ready-node.yaml 2>&1)
if ! echo "$output" | grep -q "none"; then
    echo "FAIL: ready node should have no issue"
    echo "$output"
    exit 1
fi

echo "PASS: node_notready_analyzer.py runs correctly"
