#!/usr/bin/env bash
# Integration for B65: group model CLI, unit and YAML suites, install guard. No cluster.
# Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
out="$(python3 "$HERE/group_sim.py" --serving 4 --size 8 --mtbf-days 30 --restart-min 10 --target 0.999)"
grep -q 'need 5 replicas (40 pods)' <<<"$out" || fail "group model changed: $out"
out1="$(python3 "$HERE/group_sim.py" --serving 4 --size 1 --mtbf-days 30 --restart-min 10 --target 0.999)"
grep -q 'need 4 replicas (4 pods)' <<<"$out1" || fail "size-1 groups should need no spare: $out1"
python3 "$HERE/tests/test_group_sim.py" >/dev/null 2>&1 || fail "group tests"
python3 "$HERE/tests/test_manifests.py" >/dev/null 2>&1 || fail "manifest tests"
if LWS_VERSION="" "$HERE/install.sh" >/dev/null 2>&1; then fail "install ran unpinned"; fi
echo "PASS: group model, manifests and install guard"
