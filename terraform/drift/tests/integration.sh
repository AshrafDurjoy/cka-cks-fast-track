#!/usr/bin/env bash
# Integration for B76: unit suites, the report on fixtures through its command line, and, when terraform is installed, a
# real plan made offline with the built-in terraform_data provider (no download, scratch directory, local state).
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
SCRATCH="$(mktemp -d "${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/drift.XXXXXX")"
trap 'rm -rf "$SCRATCH"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_drift_report.py" >/dev/null 2>&1 || fail "report tests"
python3 "$HERE/tests/test_template.py" >/dev/null 2>&1 || fail "template tests"

rc=0; python3 "$HERE/drift_report.py" < "$HERE/fake/real-update.json" > "$SCRATCH/u.txt" || rc=$?
[[ $rc -eq 0 ]] || fail "real update plan should exit 0, got $rc"
grep -q 'update   terraform_data.a' "$SCRATCH/u.txt" || fail "update not listed"
rc=0; python3 "$HERE/drift_report.py" --stateful terraform_data < "$HERE/fake/real-replace.json" > "$SCRATCH/r.txt" || rc=$?
[[ $rc -eq 2 ]] || fail "replace of a stateful type should exit 2, got $rc"
echo '[]' | python3 "$HERE/drift_report.py" >/dev/null 2>&1 && fail "bad input accepted"

if command -v terraform >/dev/null 2>&1; then
  cd "$SCRATCH"
  printf 'resource "terraform_data" "a" {\n  input = "one"\n}\n' > main.tf
  terraform init -input=false >/dev/null 2>&1 || fail "terraform init (built-in provider only)"
  terraform apply -input=false -auto-approve >/dev/null 2>&1 || fail "terraform apply in scratch"
  printf 'resource "terraform_data" "a" {\n  input            = "two"\n  triggers_replace = "v2"\n}\n' > main.tf
  terraform plan -input=false -out=p >/dev/null 2>&1 || fail "terraform plan"
  terraform show -json p > plan.json
  rc=0; python3 "$HERE/drift_report.py" --stateful terraform_data < plan.json > live.txt || rc=$?
  [[ $rc -eq 2 ]] || fail "live replace plan of a stateful type should exit 2, got $rc: $(cat live.txt)"
  grep -q 'because of: triggers_replace' live.txt || fail "replace path missing from live report"
  echo "live terraform check: ran"
else
  echo "live terraform check: skipped (terraform not installed)"
fi
echo "PASS: report agrees with fixtures, template parses, live plan read"
