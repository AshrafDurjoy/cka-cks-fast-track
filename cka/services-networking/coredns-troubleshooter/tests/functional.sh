#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Functional test ==="
result=$(python3 -c "import coredns_troubleshooter as m; print(m.get_coredns_configmap())")
if [ "$result" != "coredns" ]; then echo "FAIL"; exit 1; fi
echo "PASS"
