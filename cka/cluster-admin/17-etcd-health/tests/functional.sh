#!/usr/bin/env bash
# Functional test: validates diagnosis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: etcd_health.py ==="

# Test quorum calculation
result=$(python3 -c "
import etcd_health as m
print(m.quorum_needed(3))
")
if [ "$result" != "2" ]; then
    echo "FAIL: 3-member cluster needs 2 for quorum"
    exit 1
fi

# Test alarm parsing
result=$(python3 -c "
import etcd_health as m
alarms = m.parse_alarms('memberID:abc alarm:NOSPACE')
print(len(alarms))
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect NOSPACE alarm"
    exit 1
fi

# Test diagnosis
result=$(python3 -c "
import etcd_health as m
status = {'members': [], 'alarms': ['NOSPACE'], 'leader': None}
diag = m.diagnose_cluster(status)
print(diag['issue'])
")
if [ "$result" != "alarm_active" ]; then
    echo "FAIL: should diagnose alarm"
    exit 1
fi

echo "PASS: diagnosis logic works correctly"
