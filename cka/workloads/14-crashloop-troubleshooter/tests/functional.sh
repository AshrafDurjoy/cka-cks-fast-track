#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: crashloop_analyzer.py ==="

# Test exit code interpretation
result=$(python3 -c "
import crashloop_analyzer as m
r = m.interpret_exit_code(137)
print(r['category'])
")
if [ "$result" != "oom_killed" ]; then
    echo "FAIL: 137 should be oom_killed"
    exit 1
fi

# Test diagnosis
result=$(python3 -c "
import crashloop_analyzer as m
status = {'last_exit_code': 1, 'termination_reason': 'Error'}
d = m.diagnose_crashloop(status)
print(d['issue'])
")
if [ "$result" != "application_error" ]; then
    echo "FAIL: exit code 1 should be application_error"
    exit 1
fi

echo "PASS: analysis logic works correctly"
