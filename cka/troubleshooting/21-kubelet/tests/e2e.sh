#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== E2E test: kubelet_troubleshooter.py ==="
python3 kubelet_troubleshooter.py
output=$(python3 kubelet_troubleshooter.py --json 2>&1)
if ! echo "$output" | grep -q '"debug_commands"'; then
    echo "FAIL: JSON output should have debug_commands"; exit 1
fi
echo "PASS: E2E test complete"
