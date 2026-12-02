#!/usr/bin/env bash
# Functional test: validates parsing and checks
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: quota_compliance.py ==="

# Test resource parsing
result=$(python3 -c "
import quota_compliance as m
print(m.parse_resource_value('500m', 'cpu'))
")
if [ "$result" != "0.5" ]; then
    echo "FAIL: 500m should parse to 0.5"
    exit 1
fi

result=$(python3 -c "
import quota_compliance as m
print(int(m.parse_resource_value('1Gi', 'memory')))
")
expected=$((1024**3))
if [ "$result" != "$expected" ]; then
    echo "FAIL: 1Gi should parse to $expected bytes"
    exit 1
fi

# Test high usage detection
result=$(python3 -c "
import quota_compliance as m
rq = {
    'metadata': {'name': 'q', 'namespace': 'default'},
    'spec': {'hard': {'requests.cpu': '10'}},
    'status': {'hard': {'requests.cpu': '10'}, 'used': {'requests.cpu': '9'}}
}
findings = m.check_resourcequota(rq)
print(len([f for f in findings if f['severity'] == 'warning']))
")
if [ "$result" != "1" ]; then
    echo "FAIL: should have 1 warning for high usage"
    exit 1
fi

echo "PASS: parsing and checks work correctly"
