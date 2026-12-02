#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: dns_analyzer.py ==="

# Test resolv.conf parsing
result=$(python3 -c "
import dns_analyzer as m
content = '''nameserver 10.96.0.10
options ndots:3'''
rc = m.parse_resolv_conf(content)
print(rc['ndots'])
")
if [ "$result" != "3" ]; then
    echo "FAIL: should parse ndots:3"
    exit 1
fi

# Test corefile check
result=$(python3 -c "
import dns_analyzer as m
corefile = '.:53 { forward . 8.8.8.8 }'
issues = m.check_corefile(corefile)
print(len(issues))
")
if [ "$result" == "0" ]; then
    echo "FAIL: should flag missing kubernetes plugin"
    exit 1
fi

echo "PASS: analysis logic works correctly"
