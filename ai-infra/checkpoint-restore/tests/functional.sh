#!/usr/bin/env bash
# Functional test: validates the model's recommendations
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: ckpt_model.py recommendations ==="

# Test that fast restore gives positive recommendation
result=$(python3 -c "
import ckpt_model
r = ckpt_model.compare_scenarios(
    checkpoint_gb=12.0,
    restore_bandwidth_gbps=25.0,  # Fast NVMe
    image_gb=50.0,
    pull_bandwidth_mbps=200.0,
    load_time_s=90.0,
)
print(r['recommendation'])
print(r['speedup'])
")
if ! echo "$result" | grep -q "checkpoint/restore"; then
    echo "FAIL: fast restore should recommend checkpoint/restore"
    echo "Got: $result"
    exit 1
fi

# Test that slow restore gives cold start recommendation
result=$(python3 -c "
import ckpt_model
r = ckpt_model.compare_scenarios(
    checkpoint_gb=200.0,  # Huge checkpoint
    restore_bandwidth_gbps=1.0,  # Slow storage
    image_gb=10.0,  # Small cached image
    pull_bandwidth_mbps=1000.0,
    load_time_s=30.0,
)
print(r['recommendation'])
")
if ! echo "$result" | grep -q "Cold start"; then
    echo "FAIL: slow restore should recommend cold start"
    echo "Got: $result"
    exit 1
fi

echo "PASS: recommendations are sensible"
