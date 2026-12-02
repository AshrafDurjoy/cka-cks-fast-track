#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: apiserver_health.py ==="

# Test health response parsing
result=$(python3 -c "
import apiserver_health as m
r = m.parse_health_response(200, 'ok')
print(r['status'])
")
if [ "$result" != "healthy" ]; then
    echo "FAIL: 200 should be healthy"
    exit 1
fi

# Test diagnosis
result=$(python3 -c "
import apiserver_health as m
d = m.diagnose_health_failure({'failed_checks': ['etcd']})
print(d['issue'])
")
if [ "$result" != "etcd_unavailable" ]; then
    echo "FAIL: should diagnose etcd_unavailable"
    exit 1
fi

echo "PASS: analysis logic works correctly"
