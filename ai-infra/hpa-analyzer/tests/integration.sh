#!/usr/bin/env bash
# Integration test: runs hpa_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: hpa_analyzer.py ==="

output=$(python3 hpa_analyzer.py tests/fixtures/good-hpa.yaml 2>&1)
if ! echo "$output" | grep -q "Scale-up lag"; then
    echo "FAIL: should show scale-up lag"
    echo "$output"
    exit 1
fi

output=$(python3 hpa_analyzer.py tests/fixtures/default-hpa.yaml 2>&1)
if ! echo "$output" | grep -q -i "cpu"; then
    echo "FAIL: should flag CPU-only metric"
    echo "$output"
    exit 1
fi

echo "PASS: hpa_analyzer.py runs and produces expected output"
