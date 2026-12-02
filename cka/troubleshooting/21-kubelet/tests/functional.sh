#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Functional test: kubelet_troubleshooter.py ==="
result=$(python3 -c "
import kubelet_troubleshooter as m
d = m.diagnose_kubelet_error('x509: certificate has expired')
print(d['issue'])
")
if [ "$result" != "certificate_expired" ]; then
    echo "FAIL: should diagnose certificate_expired"; exit 1
fi
echo "PASS: analysis logic works correctly"
