#!/usr/bin/env bash
# Integration test: runs pdb_scale_blocker.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: pdb_scale_blocker.py ==="

output=$(python3 pdb_scale_blocker.py tests/fixtures/blocking-pdb.yaml 2>&1 || true)
if ! echo "$output" | grep -q "Blocking: 1"; then
    echo "FAIL: expected 1 blocking PDB"
    echo "$output"
    exit 1
fi

output=$(python3 pdb_scale_blocker.py tests/fixtures/healthy-pdb.yaml 2>&1)
if ! echo "$output" | grep -q "Blocking: 0"; then
    echo "FAIL: healthy PDB should not block"
    echo "$output"
    exit 1
fi

echo "PASS: pdb_scale_blocker.py runs and produces expected output"
