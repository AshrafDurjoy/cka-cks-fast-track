#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== E2E test ==="
python3 configmap_secret_troubleshooter.py
output=$(python3 configmap_secret_troubleshooter.py --json 2>&1)
if ! echo "$output" | grep -q '"mount_types"'; then echo "FAIL"; exit 1; fi
echo "PASS"
