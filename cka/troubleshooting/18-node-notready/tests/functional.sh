#!/usr/bin/env bash
# Functional test: validates diagnosis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: node_notready_analyzer.py ==="

# Test pressure detection
result=$(python3 -c "
import node_notready_analyzer as m
node = {'status': {'conditions': [{'type': 'MemoryPressure', 'status': 'True'}]}}
pressure = m.get_pressure_conditions(node)
print(len(pressure))
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect memory pressure"
    exit 1
fi

# Test taint detection
result=$(python3 -c "
import node_notready_analyzer as m
node = {'spec': {'taints': [{'key': 'node.kubernetes.io/not-ready', 'effect': 'NoSchedule'}]}}
taints = m.get_problem_taints(node)
print(len(taints))
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect problem taint"
    exit 1
fi

echo "PASS: diagnosis logic works correctly"
