#!/usr/bin/env bash
# Integration test: runs dns_analyzer.py on this machine
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Integration test: dns_analyzer.py ==="

# Test FQDN generation
output=$(python3 dns_analyzer.py --fqdn web --namespace production 2>&1)
if [ "$output" != "web.production.svc.cluster.local" ]; then
    echo "FAIL: FQDN should be web.production.svc.cluster.local"
    echo "$output"
    exit 1
fi

# Test default analysis
output=$(python3 dns_analyzer.py 2>&1)
if ! echo "$output" | grep -qi "nameserver"; then
    echo "FAIL: should show nameserver info"
    echo "$output"
    exit 1
fi

echo "PASS: dns_analyzer.py runs correctly"
