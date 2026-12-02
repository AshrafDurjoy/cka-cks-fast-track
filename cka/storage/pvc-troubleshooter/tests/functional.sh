#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: pvc_analyzer.py ==="

# Test size parsing
result=$(python3 -c "
import pvc_analyzer as m
print(m.parse_storage_size('10Gi') == 10 * 1024**3)
")
if [ "$result" != "True" ]; then
    echo "FAIL: should parse 10Gi"
    exit 1
fi

# Test capacity matching
result=$(python3 -c "
import pvc_analyzer as m
pvc = {'spec': {'resources': {'requests': {'storage': '10Gi'}}}}
pv = {'spec': {'capacity': {'storage': '20Gi'}}}
print(m.capacity_matches(pvc, pv))
")
if [ "$result" != "True" ]; then
    echo "FAIL: 20Gi PV should satisfy 10Gi PVC"
    exit 1
fi

echo "PASS: analysis logic works correctly"
