#!/usr/bin/env bash
# Integration: render the skeleton, YAML-parse every rendered file and the Crossplane files, run both
# unit suites. Needs Python 3 and PyYAML; no cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

python3 "$HERE/render.py" "$OUT" name=orders team=group:payments costCentre=cc-104 >/dev/null
python3 - "$OUT" "$HERE/crossplane" <<'PY'
import os, sys, yaml
n = 0
for top in sys.argv[1:]:
    for root, _, files in os.walk(top):
        for f in files:
            if f.endswith((".yaml", ".yml")):
                list(yaml.safe_load_all(open(os.path.join(root, f)))); n += 1
print(f"parsed {n} YAML files")
PY
grep -q 'cosign sign' "$OUT/ci/ci.yaml" || { echo "FAIL: rendered CI lost the signing step" >&2; exit 1; }
# shellcheck disable=SC2016  # literal GitHub expression, must not expand
grep -qF '${{ github.sha }}' "$OUT/ci/ci.yaml" || { echo "FAIL: GitHub expression was not kept" >&2; exit 1; }
python3 "$HERE/tests/test_template.py" >/dev/null 2>&1 || { echo "FAIL: template tests" >&2; exit 1; }
python3 "$HERE/tests/test_render.py" >/dev/null 2>&1 || { echo "FAIL: render tests" >&2; exit 1; }
find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true
echo "PASS: golden path renders, parses and passes unit tests"
