#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: scheduler_troubleshooter.py ==="

# Test event parsing
result=$(python3 -c "
import scheduler_troubleshooter as m
p = m.parse_scheduling_event('0/3 nodes are available: 3 Insufficient memory')
print(p['total_nodes'])
")
if [ "$result" != "3" ]; then
    echo "FAIL: should parse 3 nodes"
    exit 1
fi

# Test diagnosis
result=$(python3 -c "
import scheduler_troubleshooter as m
d = m.diagnose_scheduling_failure({'reasons': ['cpu']})
print(d['issue'])
")
if [ "$result" != "insufficient_resources" ]; then
    echo "FAIL: should diagnose insufficient_resources"
    exit 1
fi

echo "PASS: analysis logic works correctly"
