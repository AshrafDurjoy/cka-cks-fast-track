#!/usr/bin/env bash
# Integration test: runs ingress_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: ingress_analyzer.py ==="

output=$(python3 ingress_analyzer.py tests/fixtures/working-ingress.yaml 2>&1)
if echo "$output" | grep -q "not found"; then
    echo "FAIL: working ingress should have no issues"
    echo "$output"
    exit 1
fi

output=$(python3 ingress_analyzer.py tests/fixtures/missing-service.yaml 2>&1)
if ! echo "$output" | grep -q "not found"; then
    echo "FAIL: should detect missing service"
    echo "$output"
    exit 1
fi

echo "PASS: ingress_analyzer.py runs correctly"
