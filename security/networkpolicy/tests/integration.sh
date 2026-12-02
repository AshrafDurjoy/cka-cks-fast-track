#!/usr/bin/env bash
# Integration test: runs netpol_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: netpol_analyzer.py ==="

output=$(python3 netpol_analyzer.py tests/fixtures/good-policies.yaml 2>&1)
if ! echo "$output" | grep -q "default deny ingress: 1"; then
    echo "FAIL: should detect default deny ingress"
    echo "$output"
    exit 1
fi

output=$(python3 netpol_analyzer.py tests/fixtures/broken-policy.yaml 2>&1)
if ! echo "$output" | grep -q -i "dns"; then
    echo "FAIL: should warn about missing DNS rule"
    echo "$output"
    exit 1
fi

echo "PASS: netpol_analyzer.py runs and produces expected output"
