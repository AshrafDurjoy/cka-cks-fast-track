#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Functional test ==="
result=$(python3 -c "import configmap_secret_troubleshooter as m; d=m.diagnose_config_issue('configmap not found'); print(d['issue'])")
if [ "$result" != "not_found" ]; then echo "FAIL"; exit 1; fi
echo "PASS"
