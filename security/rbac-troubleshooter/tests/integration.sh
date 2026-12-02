#!/usr/bin/env bash
# Integration test: runs rbac_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: rbac_analyzer.py ==="

# Test with fixtures
output=$(python3 rbac_analyzer.py --subject User:alice --verb get --resource pods tests/fixtures/pod-reader.yaml 2>&1)
if ! echo "$output" | grep -qi "allowed.*true\|allowed: true"; then
    echo "FAIL: alice should be allowed to get pods"
    echo "$output"
    exit 1
fi

output=$(python3 rbac_analyzer.py --subject User:bob --verb get --resource pods tests/fixtures/pod-reader.yaml 2>&1)
if ! echo "$output" | grep -qi "allowed.*false\|allowed: false"; then
    echo "FAIL: bob should not be allowed to get pods"
    echo "$output"
    exit 1
fi

echo "PASS: rbac_analyzer.py runs correctly"
