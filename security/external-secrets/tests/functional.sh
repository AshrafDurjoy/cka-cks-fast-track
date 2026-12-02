#!/usr/bin/env bash
# Functional test: validates the checker's recommendations
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: eso_check.py recommendations ==="

# Test that long refresh interval is flagged
result=$(python3 -c "
import eso_check
spec = {
    'apiVersion': 'external-secrets.io/v1beta1',
    'kind': 'ExternalSecret',
    'spec': {
        'refreshInterval': '72h',
        'secretStoreRef': {'name': 'vault', 'kind': 'SecretStore'},
        'target': {'name': 'my-secret'},
        'data': [{'secretKey': 'pw', 'remoteRef': {'key': 'db/pw'}}]
    }
}
findings = eso_check.check_external_secret(spec)
long_findings = [f for f in findings if 'long' in f['issue'].lower()]
print(len(long_findings))
")
if [ "$result" != "1" ]; then
    echo "FAIL: long refresh interval should be flagged"
    exit 1
fi

# Test that good config has no errors
result=$(python3 -c "
import eso_check
spec = {
    'apiVersion': 'external-secrets.io/v1beta1',
    'kind': 'ExternalSecret',
    'spec': {
        'refreshInterval': '1h',
        'secretStoreRef': {'name': 'vault', 'kind': 'SecretStore'},
        'target': {'name': 'my-secret'},
        'data': [{'secretKey': 'pw', 'remoteRef': {'key': 'db/pw'}}]
    }
}
findings = eso_check.check_external_secret(spec)
errors = [f for f in findings if f['severity'] == 'error']
print(len(errors))
")
if [ "$result" != "0" ]; then
    echo "FAIL: good config should have no errors"
    exit 1
fi

echo "PASS: recommendations are sensible"
