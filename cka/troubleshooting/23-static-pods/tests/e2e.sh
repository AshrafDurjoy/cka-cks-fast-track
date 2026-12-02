#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== E2E test ==="
python3 static_pod_troubleshooter.py
output=$(python3 static_pod_troubleshooter.py --json 2>&1)
if ! echo "$output" | grep -q '"control_plane_pods"'; then echo "FAIL"; exit 1; fi
echo "PASS"
