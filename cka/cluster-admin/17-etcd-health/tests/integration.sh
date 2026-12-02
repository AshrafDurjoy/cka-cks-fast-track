#!/usr/bin/env bash
# Integration test: runs etcd_health.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: etcd_health.py ==="

# Test backup command generation
output=$(python3 etcd_health.py --backup-cmd /backup/etcd.db 2>&1)
if ! echo "$output" | grep -q "snapshot save"; then
    echo "FAIL: backup command should include snapshot save"
    echo "$output"
    exit 1
fi

# Test restore command generation
output=$(python3 etcd_health.py --restore-cmd /backup/etcd.db 2>&1)
if ! echo "$output" | grep -q "snapshot restore"; then
    echo "FAIL: restore command should include snapshot restore"
    echo "$output"
    exit 1
fi

echo "PASS: etcd_health.py runs correctly"
