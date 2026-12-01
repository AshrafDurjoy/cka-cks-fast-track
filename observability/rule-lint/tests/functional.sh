#!/usr/bin/env bash
# Functional for B91: use the tool the way a learner does. Read rules from a pipe, and see exit codes 0, 1 and 2.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/rule_lint.py" /dev/stdin < "$HERE/fake/good.yaml" | grep -q '^0 errors, 0 warnings' || fail "pipe of the good fixture"
set +e
python3 "$HERE/rule_lint.py" /dev/stdin < "$HERE/fake/bad.yaml" >/dev/null; rc1=$?
python3 "$HERE/rule_lint.py" >/dev/null; rc2=$?
python3 "$HERE/rule_lint.py" /nonexistent.yaml >/dev/null; rc3=$?
set -e
[[ "$rc1" == 1 ]] || fail "bad rules exit $rc1, want 1"
[[ "$rc2" == 2 ]] || fail "no arguments exit $rc2, want 2"
[[ "$rc3" == 2 ]] || fail "missing file exit $rc3, want 2"
echo "PASS: pipe input and exit codes 0, 1, 2"
