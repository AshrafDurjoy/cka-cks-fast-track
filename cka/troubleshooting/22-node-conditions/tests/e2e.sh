#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== E2E test: node_conditions.py ==="
python3 node_conditions.py
output=$(python3 node_conditions.py --json 2>&1)
if ! echo "$output" | grep -q '"conditions"'; then echo "FAIL"; exit 1; fi
echo "PASS"
