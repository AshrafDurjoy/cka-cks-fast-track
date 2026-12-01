#!/usr/bin/env bash
# Integration for the kubectl debug lab: the offline checks (YAML in the scripts, kubectl flags against this machine's kubectl), shellcheck
# when installed, and consistency between the four scripts. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_lab.py" >/dev/null 2>&1 || fail "offline lab tests"
for f in setup.sh verify.sh solution.sh reset.sh; do
  bash -n "$HERE/$f" || fail "syntax error in $f"
  [[ -x "$HERE/$f" ]] || fail "$f is not executable"
done
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck -x -P SCRIPTDIR "$HERE"/*.sh "$HERE"/tests/*.sh || fail "shellcheck"
fi
grep -q 'answer.txt' "$HERE/setup.sh" || fail "setup does not mention answer.txt"
grep -q 'answer.txt' "$HERE/verify.sh" || fail "verify does not read answer.txt"
grep -q 'answer.txt' "$HERE/solution.sh" || fail "solution does not write answer.txt"
grep -q 'answer.txt' "$HERE/reset.sh" || fail "reset does not remove answer.txt"
echo "PASS: lab files parse, kubectl debug flags exist in this kubectl, scripts agree"
