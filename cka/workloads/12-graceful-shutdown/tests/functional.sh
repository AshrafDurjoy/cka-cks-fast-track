#!/usr/bin/env bash
# Functional test: validates the checker's recommendations
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: shutdown_check.py recommendations ==="

# Test that short sleep is flagged
result=$(python3 -c "
import shutdown_check
spec = {
    'spec': {
        'template': {
            'spec': {
                'containers': [{
                    'name': 'app',
                    'image': 'nginx',
                    'lifecycle': {
                        'preStop': {
                            'exec': {'command': ['sleep', '2']}
                        }
                    }
                }],
                'terminationGracePeriodSeconds': 30
            }
        }
    }
}
findings = shutdown_check.check_graceful_shutdown(spec)
short_findings = [f for f in findings if 'short' in f['issue'].lower()]
print(len(short_findings))
")
if [ "$result" != "1" ]; then
    echo "FAIL: short sleep should be flagged"
    echo "Got: $result"
    exit 1
fi

# Test that good config has no errors
result=$(python3 -c "
import shutdown_check
spec = {
    'spec': {
        'minReadySeconds': 5,
        'template': {
            'spec': {
                'containers': [{
                    'name': 'app',
                    'image': 'nginx',
                    'readinessProbe': {'httpGet': {'path': '/health', 'port': 80}},
                    'lifecycle': {
                        'preStop': {
                            'exec': {'command': ['sh', '-c', 'sleep 10 && nginx -s quit']}
                        }
                    }
                }],
                'terminationGracePeriodSeconds': 60
            }
        }
    }
}
findings = shutdown_check.check_graceful_shutdown(spec)
errors = [f for f in findings if f['severity'] == 'error']
print(len(errors))
")
if [ "$result" != "0" ]; then
    echo "FAIL: good config should have no errors"
    exit 1
fi

echo "PASS: recommendations are sensible"
