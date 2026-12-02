#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Integration test: kubelet_troubleshooter.py ==="
output=$(python3 kubelet_troubleshooter.py 2>&1)
if ! echo "$output" | grep -qi "kubelet"; then
    echo "FAIL: should show kubelet info"; exit 1
fi
echo "PASS: kubelet_troubleshooter.py runs correctly"
