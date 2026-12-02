#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Integration test ==="
output=$(python3 static_pod_troubleshooter.py 2>&1)
if ! echo "$output" | grep -qi "manifest"; then echo "FAIL"; exit 1; fi
echo "PASS"
