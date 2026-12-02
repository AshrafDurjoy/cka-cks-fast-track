#!/usr/bin/env bash
# Integration test: runs eso_check.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: eso_check.py ==="

output=$(python3 eso_check.py tests/fixtures/broken-es.yaml 2>&1 || true)
if ! echo "$output" | grep -q "refreshInterval"; then
    echo "FAIL: expected refreshInterval finding"
    exit 1
fi
if ! echo "$output" | grep -q "secretStoreRef"; then
    echo "FAIL: expected secretStoreRef finding"
    exit 1
fi

output=$(python3 eso_check.py tests/fixtures/good-es.yaml 2>&1)
if echo "$output" | grep -q "ERROR"; then
    echo "FAIL: good ExternalSecret should have no errors"
    echo "$output"
    exit 1
fi

echo "PASS: eso_check.py runs and produces expected output"
