#!/usr/bin/env bash
# Functional test: validates diagnosis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: ingress_analyzer.py ==="

# Test error code diagnosis
result=$(python3 ingress_analyzer.py --error 404 2>&1)
if ! echo "$result" | grep -qi "path"; then
    echo "FAIL: 404 diagnosis should mention path"
    exit 1
fi

result=$(python3 ingress_analyzer.py --error 503 2>&1)
if ! echo "$result" | grep -qi "backend"; then
    echo "FAIL: 503 diagnosis should mention backend"
    exit 1
fi

# Test validation logic
result=$(python3 -c "
import ingress_analyzer as m
ingress = {'spec': {}}
issues = m.validate_ingress(ingress)
print(len(issues))
")
if [ "$result" == "0" ]; then
    echo "FAIL: should flag missing rules"
    exit 1
fi

echo "PASS: diagnosis logic works correctly"
