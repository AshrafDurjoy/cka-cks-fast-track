#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Functional test ==="
result=$(python3 -c "import static_pod_troubleshooter as m; print(m.get_static_pod_path())")
if [ "$result" != "/etc/kubernetes/manifests" ]; then echo "FAIL"; exit 1; fi
echo "PASS"
