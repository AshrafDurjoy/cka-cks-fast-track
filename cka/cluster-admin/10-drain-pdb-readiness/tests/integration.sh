#!/usr/bin/env bash
# Integration for B75: unit suite, the checker's command line on the broken and fixed fixtures, and a check that the
# lab scripts are consistent with the fixtures. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_pdb_check.py" >/dev/null 2>&1 || fail "unit tests"
out="$(python3 "$HERE/pdb_check.py" < "$HERE/fake/broken.json")" && fail "broken fixture should exit 1"
grep -q 'no-disruption-allowed' <<<"$out" || fail "missing no-disruption finding"
grep -q 'overlapping-pdbs' <<<"$out" || fail "missing overlap finding"
python3 "$HERE/pdb_check.py" < "$HERE/fake/fixed.json" | grep -q 'No drain blockers' || fail "fixed fixture not clean"
echo '{"x":1}' | python3 "$HERE/pdb_check.py" >/dev/null 2>&1 && fail "bad input accepted"
# B80: consolidation blockers are warnings, they name the pods and do not change the exit code
rc=0; out="$(python3 "$HERE/pdb_check.py" < "$HERE/fake/consolidation.json")" || rc=$?
[[ $rc -eq 0 ]] || fail "warnings alone should exit 0, got $rc"
grep -q 'do-not-disrupt-pod .*train-0' <<<"$out" || fail "do-not-disrupt pod not named"
grep -q 'bare-pod .*debug-shell' <<<"$out" || fail "bare pod not named"
# the lab's namespace, budgets and fix must match what the fixtures describe
grep -q 'NS=cka-adm-10' "$HERE/setup.sh" || fail "setup namespace"
grep -q 'minAvailable: 3' "$HERE/setup.sh" || fail "setup budget a"
grep -q 'maxUnavailable: 1' "$HERE/setup.sh" || fail "setup budget b"
grep -q 'delete pdb web-b' "$HERE/solution.sh" || fail "solution does not remove the overlap"
grep -q '"minAvailable":2' "$HERE/solution.sh" || fail "solution does not make room"
echo "PASS: checker agrees with the broken and fixed fixtures and the lab scripts"
