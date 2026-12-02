#!/usr/bin/env bash
# Integration test: runs quota_compliance.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: quota_compliance.py ==="

output=$(python3 quota_compliance.py tests/fixtures/good-namespace.yaml 2>&1)
if ! echo "$output" | grep -q "Errors: 0"; then
    echo "FAIL: good namespace should have no errors"
    echo "$output"
    exit 1
fi

output=$(python3 quota_compliance.py tests/fixtures/warning-namespace.yaml 2>&1 || true)
if ! echo "$output" | grep -q "Warnings:"; then
    echo "FAIL: warning namespace should have warnings"
    echo "$output"
    exit 1
fi

echo "PASS: quota_compliance.py runs and produces expected output"
