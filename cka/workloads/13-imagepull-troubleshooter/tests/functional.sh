#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: imagepull_analyzer.py ==="

# Test image parsing
result=$(python3 -c "
import imagepull_analyzer as m
p = m.parse_image('nginx')
print(p['repository'])
")
if [ "$result" != "library/nginx" ]; then
    echo "FAIL: nginx should be library/nginx"
    exit 1
fi

# Test diagnosis
result=$(python3 -c "
import imagepull_analyzer as m
diag = m.diagnose_pull_error('app:v1', 'toomanyrequests: rate limit')
print(diag['issue'])
")
if [ "$result" != "rate_limited" ]; then
    echo "FAIL: should diagnose rate limit"
    exit 1
fi

echo "PASS: analysis logic works correctly"
