#!/usr/bin/env bash
# Functional test: validates diagnosis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: svc_endpoint_analyzer.py ==="

# Test readiness check
result=$(python3 -c "
import svc_endpoint_analyzer as m
pod = {'status': {'phase': 'Running', 'conditions': [{'type': 'Ready', 'status': 'True'}]}}
print('1' if m.is_pod_ready(pod) else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect ready pod"
    exit 1
fi

# Test port matching
result=$(python3 -c "
import svc_endpoint_analyzer as m
svc = {'spec': {'ports': [{'port': 80, 'targetPort': 8080}]}}
pod = {'spec': {'containers': [{'ports': [{'containerPort': 8080}]}]}}
check = m.check_port_match(svc, pod)
print('1' if check['ports_match'] else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: should match port"
    exit 1
fi

echo "PASS: diagnosis logic works correctly"
