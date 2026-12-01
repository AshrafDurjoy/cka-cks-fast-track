#!/usr/bin/env bash
# Integration for B60: regenerate the fake export, run the report end to end, check the plan and the
# dry-run kubectl lines, run all suites, parse the rules. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
cd "$HERE"
python3 fake/make_samples.py > fake/samples.json
out="$(python3 report.py fake/samples.json --apply-plan --owner nb-alice)"
grep -q 'ml/nb-alice (notebook.*-> scale-to-zero' <<<"$out" || fail "notebook not planned for scale to zero"
grep -q 'ml/train-llm (training.*-> page-owner' <<<"$out" || fail "training not paged"
grep -q 'ml/nb-keep .*-> skip (keep)' <<<"$out" || fail "keep annotation ignored"
grep -q '^team research: allocated 27.0 GPU h, used 5.6' <<<"$out" || fail "cost line changed: $out"
grep -q 'would run: kubectl --context kind-cka -n ml scale deployment nb-alice --replicas=0' <<<"$out" || fail "no scale line"
[[ "$(grep -c 'would run:' <<<"$out")" == 2 ]] || fail "only the notebook may get kubectl calls"
python3 tests/test_idle.py >/dev/null 2>&1 || fail "idle tests"
python3 tests/test_report.py >/dev/null 2>&1 || fail "report tests"
python3 -c "import yaml; yaml.safe_load(open('rules/gpu-idle.yaml'))" || fail "rules YAML"
echo "PASS: fake export to plan, costs and dry-run calls"
