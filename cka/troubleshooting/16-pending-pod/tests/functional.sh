#!/usr/bin/env bash
# Functional test: validates diagnosis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: pending_analyzer.py ==="

# Test event analysis
result=$(python3 -c "
import pending_analyzer as m
event = {'reason': 'FailedScheduling', 'message': '0/3 nodes are available: 3 Insufficient cpu.'}
analysis = m.analyze_scheduling_event(event)
print(analysis['reason'])
")
if [ "$result" != "insufficient_resources" ]; then
    echo "FAIL: should detect insufficient_resources"
    exit 1
fi

# Test taint diagnosis
result=$(python3 -c "
import pending_analyzer as m
pod = {'spec': {'containers': [{'name': 'app'}]}}
nodes = [{'metadata': {'name': 'node1'}, 'spec': {'taints': [{'key': 'gpu', 'value': 'true', 'effect': 'NoSchedule'}]}}]
diag = m.diagnose_taints(pod, nodes)
print(len(diag['untolerated_taints']))
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect untolerated taint"
    exit 1
fi

echo "PASS: diagnosis logic works correctly"
