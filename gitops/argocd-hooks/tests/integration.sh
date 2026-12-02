#!/usr/bin/env bash
# Integration for B79: unit suite, the checker's command line on the broken and fixed trees (exact problem kinds), the checker
# on this repo's own gitops tree, and a bad-argument check. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_argo_check.py" >/dev/null 2>&1 || fail "unit tests"

rc=0; out="$(python3 "$HERE/argo_check.py" "$HERE/fake/broken")" || rc=$?
[[ $rc -eq 1 ]] || fail "broken tree should exit 1, got $rc"
for k in unknown-hook-phase hook-without-delete-policy migration-not-a-hook selfheal-skips-hooks wave-order postsync-no-rollback; do
  grep -q "$k" <<<"$out" || fail "broken tree: missing $k"
done
python3 "$HERE/argo_check.py" "$HERE/fake/fixed" | grep -q 'No Argo CD hook or wave problems' || fail "fixed tree should be clean"
python3 "$HERE/argo_check.py" "$ROOT/gitops" | grep -q 'No Argo CD hook or wave problems' || fail "the repo's own gitops tree should be clean"
if python3 "$HERE/argo_check.py" /no/such/dir >/dev/null 2>&1; then fail "missing directory accepted"; fi
if python3 "$HERE/argo_check.py" >/dev/null 2>&1; then fail "no argument accepted"; fi
echo "PASS: broken tree shows all six kinds, fixed tree is clean, the repo's own tree is clean"
