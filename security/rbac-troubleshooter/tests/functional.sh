#!/usr/bin/env bash
# Functional test: validates analysis logic
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Functional test: rbac_analyzer.py ==="

# Test role_allows function
result=$(python3 -c "
import rbac_analyzer as m
role = {'rules': [{'apiGroups': [''], 'resources': ['pods'], 'verbs': ['get', 'list']}]}
print('1' if m.role_allows(role, '', 'pods', 'get') else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: role should allow get pods"
    exit 1
fi

# Test binding_matches_subject
result=$(python3 -c "
import rbac_analyzer as m
binding = {'subjects': [{'kind': 'User', 'name': 'alice'}]}
print('1' if m.binding_matches_subject(binding, 'User', 'alice', None) else '0')
")
if [ "$result" != "1" ]; then
    echo "FAIL: binding should match user alice"
    exit 1
fi

echo "PASS: analysis logic works correctly"
