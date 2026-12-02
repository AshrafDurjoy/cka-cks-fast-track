#!/usr/bin/env bash
# Functional test: validates lag estimation
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: hpa_analyzer.py ==="

# Test lag estimation
result=$(python3 -c "
import hpa_analyzer as m
hpa = {'spec': {'behavior': {'scaleUp': {'stabilizationWindowSeconds': 0}}}}
lag = m.estimate_scaling_lag(hpa)
print(lag['scaleup_seconds'])
")
if [ "$result" -gt 60 ]; then
    echo "FAIL: scale-up lag with zero window should be under 60s"
    exit 1
fi

# Test cold start estimation
result=$(python3 -c "
import hpa_analyzer as m
cpu = m.estimate_cold_start(500, False, False)
gpu = m.estimate_cold_start(500, False, True)
print('1' if gpu > cpu else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: GPU cold start should be longer than CPU"
    exit 1
fi

echo "PASS: lag estimation works correctly"
