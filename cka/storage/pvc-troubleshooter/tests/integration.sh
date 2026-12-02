#!/usr/bin/env bash
# Integration test: runs pvc_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: pvc_analyzer.py ==="

# Test with matching PV
output=$(python3 pvc_analyzer.py tests/fixtures/matching-pv.yaml 2>&1)
if echo "$output" | grep -qi "no_matching_pv"; then
    echo "FAIL: should find matching PV"
    echo "$output"
    exit 1
fi

# Test with no matching
output=$(python3 pvc_analyzer.py tests/fixtures/no-matching.yaml 2>&1)
if ! echo "$output" | grep -qi "storage_class_not_found\|no_matching"; then
    echo "FAIL: should detect no matching PV or storage class"
    echo "$output"
    exit 1
fi

echo "PASS: pvc_analyzer.py runs correctly"
