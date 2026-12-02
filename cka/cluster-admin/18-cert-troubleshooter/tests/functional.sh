#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: cert_troubleshooter.py ==="

# Test error diagnosis
result=$(python3 -c "
import cert_troubleshooter as m
d = m.diagnose_cert_error('x509: certificate has expired')
print(d['issue'])
")
if [ "$result" != "expired" ]; then
    echo "FAIL: should detect expired"
    exit 1
fi

# Test unknown CA
result=$(python3 -c "
import cert_troubleshooter as m
d = m.diagnose_cert_error('certificate signed by unknown authority')
print(d['issue'])
")
if [ "$result" != "unknown_ca" ]; then
    echo "FAIL: should detect unknown_ca"
    exit 1
fi

echo "PASS: analysis logic works correctly"
