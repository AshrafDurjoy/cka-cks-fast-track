#!/usr/bin/env bash
# E2E test: runs the analyzer with demo data
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: imagepull_analyzer.py ==="

# Normal output
python3 imagepull_analyzer.py --image myapp:v1 --error "unauthorized: authentication required"

# JSON output
output=$(python3 imagepull_analyzer.py --json --image nginx:wrong --error "manifest not found" 2>&1)
if ! echo "$output" | grep -q '"issue":'; then
    echo "FAIL: JSON output should have issue field"
    echo "$output"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
