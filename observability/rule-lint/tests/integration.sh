#!/usr/bin/env bash
# Integration for B91: unit suite, the bad fixture fails with the expected codes, the good fixture passes even with --strict,
# and the repo's own rule files have no errors. No cluster, no promtool needed.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_rule_lint.py" >/dev/null 2>&1 || fail "unit tests"
out="$(python3 "$HERE/rule_lint.py" "$HERE/fake/bad.yaml" || true)"
for code in counter-raw stale-reason phase-no-owner divide-no-guard short-range no-for no-runbook no-severity; do
  grep -q "$code" <<<"$out" || fail "bad fixture should show $code"
done
if python3 "$HERE/rule_lint.py" "$HERE/fake/bad.yaml" >/dev/null; then fail "bad fixture should exit 1"; fi
python3 "$HERE/rule_lint.py" --strict "$HERE/fake/good.yaml" >/dev/null || fail "good fixture should pass strict"
python3 "$HERE/rule_lint.py" "$ROOT"/observability/rules/*.yaml | tail -1 | grep -q '^0 errors' || fail "repo rules have an error"
echo "PASS: unit tests, fixtures and the repo's own rules (no errors)"
