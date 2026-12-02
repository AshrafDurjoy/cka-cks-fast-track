#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Integration test ==="
output=$(python3 coredns_troubleshooter.py 2>&1)
if ! echo "$output" | grep -qi "coredns"; then echo "FAIL"; exit 1; fi
echo "PASS"
