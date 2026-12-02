#!/usr/bin/env bash
# E2E test: runs the checker on multiple fixtures
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: pdb_scale_blocker.py on fixtures ==="

python3 pdb_scale_blocker.py tests/fixtures/healthy-pdb.yaml tests/fixtures/blocking-pdb.yaml || true

# JSON output
output=$(python3 pdb_scale_blocker.py --json tests/fixtures/blocking-pdb.yaml 2>&1 || true)
if ! echo "$output" | grep -q '"blocking_count": 1'; then
    echo "FAIL: JSON output should show 1 blocker"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
