#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Functional test: node_conditions.py ==="
result=$(python3 -c "
import node_conditions as m
c = {'type': 'Ready', 'status': 'False'}
print(m.analyze_condition(c)['health'])
")
if [ "$result" != "critical" ]; then echo "FAIL"; exit 1; fi
echo "PASS"
