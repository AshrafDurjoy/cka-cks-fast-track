#!/usr/bin/env bash
# Integration test: runs shutdown_check.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: shutdown_check.py ==="

# Run on fixtures
output=$(python3 shutdown_check.py tests/fixtures/broken-deployment.yaml 2>&1)
if ! echo "$output" | grep -q "preStop"; then
    echo "FAIL: expected preStop finding in broken deployment"
    exit 1
fi
if ! echo "$output" | grep -q "readinessProbe"; then
    echo "FAIL: expected readinessProbe finding in broken deployment"
    exit 1
fi

output=$(python3 shutdown_check.py tests/fixtures/good-deployment.yaml 2>&1)
if echo "$output" | grep -q "ERROR"; then
    echo "FAIL: good deployment should have no errors"
    echo "$output"
    exit 1
fi

echo "PASS: shutdown_check.py runs and produces expected output"
