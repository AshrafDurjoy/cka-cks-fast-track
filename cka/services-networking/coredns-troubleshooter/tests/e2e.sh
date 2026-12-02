#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== E2E test ==="
python3 coredns_troubleshooter.py
output=$(python3 coredns_troubleshooter.py --json 2>&1)
if ! echo "$output" | grep -q '"defaults"'; then echo "FAIL"; exit 1; fi
echo "PASS"
