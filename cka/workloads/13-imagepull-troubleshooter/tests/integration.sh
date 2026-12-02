#!/usr/bin/env bash
# Integration test: runs imagepull_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: imagepull_analyzer.py ==="

# Test image parsing
output=$(python3 imagepull_analyzer.py --parse gcr.io/my-project/app:v1 2>&1)
if ! echo "$output" | grep -q "gcr.io"; then
    echo "FAIL: should parse gcr.io registry"
    echo "$output"
    exit 1
fi

# Test default analysis
output=$(python3 imagepull_analyzer.py --image nginx:wrong --error "manifest not found" 2>&1)
if ! echo "$output" | grep -qi "tag"; then
    echo "FAIL: should diagnose tag issue"
    echo "$output"
    exit 1
fi

echo "PASS: imagepull_analyzer.py runs correctly"
