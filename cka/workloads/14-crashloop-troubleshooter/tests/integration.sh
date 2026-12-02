#!/usr/bin/env bash
# Integration test: runs crashloop_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: crashloop_analyzer.py ==="

# Test exit code interpretation
output=$(python3 crashloop_analyzer.py --exit-code 137 2>&1)
if ! echo "$output" | grep -qi "oom"; then
    echo "FAIL: should identify 137 as OOM"
    echo "$output"
    exit 1
fi

output=$(python3 crashloop_analyzer.py --exit-code 139 2>&1)
if ! echo "$output" | grep -qi "seg"; then
    echo "FAIL: should identify 139 as segfault"
    echo "$output"
    exit 1
fi

echo "PASS: crashloop_analyzer.py runs correctly"
