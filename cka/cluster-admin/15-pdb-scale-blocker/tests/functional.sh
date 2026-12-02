#!/usr/bin/env bash
# Functional test: validates recommendations
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: pdb_scale_blocker.py recommendations ==="

# Test that blocking PDB gets a recommendation
result=$(python3 -c "
import pdb_scale_blocker as m
pdb = {
    'metadata': {'name': 'tight', 'namespace': 'default'},
    'spec': {'minAvailable': 2, 'selector': {'matchLabels': {'app': 'web'}}},
    'status': {'currentHealthy': 2, 'desiredHealthy': 2, 'expectedPods': 2, 'disruptionsAllowed': 0}
}
rec = m.recommend_fix(pdb)
print('1' if 'scale' in rec.lower() else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: should recommend scaling"
    exit 1
fi

# Test slack calculation
result=$(python3 -c "
import pdb_scale_blocker as m
pdb = {
    'spec': {'minAvailable': 2},
    'status': {'currentHealthy': 5, 'expectedPods': 5}
}
print(m.calculate_slack(pdb))
")
if [ "$result" != "3" ]; then
    echo "FAIL: slack should be 3"
    exit 1
fi

echo "PASS: recommendations are sensible"
