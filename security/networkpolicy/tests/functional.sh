#!/usr/bin/env bash
# Functional test: validates detection logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: netpol_analyzer.py ==="

# Test default deny detection
result=$(python3 -c "
import netpol_analyzer as m
policy = {
    'metadata': {'name': 'deny', 'namespace': 'default'},
    'spec': {'podSelector': {}, 'policyTypes': ['Ingress']}
}
print('1' if m.is_default_deny_ingress(policy) else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect default deny ingress"
    exit 1
fi

# Test DNS egress detection
result=$(python3 -c "
import netpol_analyzer as m
policy = {
    'spec': {
        'egress': [{
            'to': [{'namespaceSelector': {'matchLabels': {'kubernetes.io/metadata.name': 'kube-system'}}}],
            'ports': [{'port': 53, 'protocol': 'UDP'}]
        }]
    }
}
print('1' if m.allows_dns_egress(policy) else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: should detect DNS egress rule"
    exit 1
fi

echo "PASS: detection logic works correctly"
