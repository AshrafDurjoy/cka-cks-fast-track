#!/usr/bin/env bash
# Integration for B66: forecast CLI result, exporter on a real plan, unit suites, YAML. No cluster.
# Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
out="$(python3 "$HERE/forecast.py" --weeks 3 --per-replica 10)"
grep -q '^reactive: short [1-9]' <<<"$out" || fail "reactive should fall short: $out"
grep -q '^predictive: short 0 hours' <<<"$out" || fail "predictive should not fall short: $out"
trig="$(python3 -c 'import json; print(json.dumps([1]*9+[10]*3+[1]*12))' | python3 "$HERE/export.py" --lead-min 10 --baseline 1)"
grep -q '"start": "50 8 \* \* \*"' <<<"$trig" || fail "export did not start early: $trig"
python3 "$HERE/tests/test_forecast.py" >/dev/null 2>&1 || fail "forecast tests"
python3 "$HERE/tests/test_export.py" >/dev/null 2>&1 || fail "export tests"
python3 -c "import yaml; list(yaml.safe_load_all(open('$HERE/demo.yaml')))" || fail "demo YAML"
echo "PASS: forecast beats reactive, exporter starts windows early, manifests parse"
