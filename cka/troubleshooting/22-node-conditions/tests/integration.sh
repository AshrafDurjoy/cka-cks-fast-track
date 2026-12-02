#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Integration test: node_conditions.py ==="
output=$(python3 node_conditions.py 2>&1)
if ! echo "$output" | grep -qi "ready"; then echo "FAIL"; exit 1; fi
echo "PASS"
