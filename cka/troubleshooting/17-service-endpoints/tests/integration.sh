#!/usr/bin/env bash
# Integration test: runs svc_endpoint_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: svc_endpoint_analyzer.py ==="

output=$(python3 svc_endpoint_analyzer.py tests/fixtures/selector-mismatch.yaml 2>&1)
if ! echo "$output" | grep -q "selector_mismatch"; then
    echo "FAIL: should detect selector mismatch"
    echo "$output"
    exit 1
fi

output=$(python3 svc_endpoint_analyzer.py tests/fixtures/working-service.yaml 2>&1)
if ! echo "$output" | grep -q "none"; then
    echo "FAIL: working service should have no issue"
    echo "$output"
    exit 1
fi

echo "PASS: svc_endpoint_analyzer.py runs and produces expected output"
