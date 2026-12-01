#!/usr/bin/env bash
# Integration for B87: unit suite, then the command line on three fixture manifests (an ML image, an upgrade that changes only the app
# layer, an upgrade that rebuilds the weights layer), both profiles, an index refused, and bad input. No registry, no cluster.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_image_pull.py" >/dev/null 2>&1 || fail "unit tests"
cd "$HERE"

slow="$(python3 image_pull.py fake/manifest-ml-v1.json --read-fraction 0.85)"
grep -q '6 layers, 20.06 GB' <<<"$slow" || fail "layer or size line changed: $slow"
grep -q 'eager pull .*: 10.1 min' <<<"$slow" || fail "slow eager time changed"
grep -q 'reads most of the image' <<<"$slow" || fail "no warning that lazy pulling gives little for an ML start"

fast="$(python3 image_pull.py fake/manifest-ml-v1.json --read-fraction 0.85 --profile fast)"
if grep -q 'eager pull .*min' <<<"$fast"; then fail "the fast profile should pull in under 10 minutes"; fi

small="$(python3 image_pull.py fake/manifest-ml-v1.json --read-fraction 0.02)"
if grep -q 'reads most of the image' <<<"$small"; then fail "warning shown for a small start read"; fi

app="$(python3 image_pull.py fake/manifest-ml-v2-app.json --upgrade-from fake/manifest-ml-v1.json)"
grep -q 'upgrade from .*: 1 layer(s), 0.06 GB to pull' <<<"$app" || fail "app-only upgrade should pull 1 layer"
if grep -q '^Advice' <<<"$app"; then fail "app-only upgrade should give no advice"; fi

w="$(python3 image_pull.py fake/manifest-ml-v2-weights.json --upgrade-from fake/manifest-ml-v1.json)"
grep -q 'upgrade from .*: 2 layer(s), 14.26 GB to pull' <<<"$w" || fail "weights upgrade size"
grep -q '^Advice: .*separate image' <<<"$w" || fail "no advice to split the weights out"

cached="$(python3 image_pull.py fake/manifest-ml-v1.json --cached "$(python3 -c 'import json;print(json.load(open("fake/manifest-ml-v1.json"))["layers"][5]["digest"])')")"
grep -q '6.06 GB to pull after the cache' <<<"$cached" || fail "caching the weights layer should leave about 6 GB"

printf '{"schemaVersion":2,"manifests":[{"platform":{"architecture":"arm64"}}]}' > "${TMPDIR:-/tmp}/index.$$.json"
if python3 image_pull.py "${TMPDIR:-/tmp}/index.$$.json" >/dev/null 2>&1; then rm -f "${TMPDIR:-/tmp}/index.$$.json"; fail "an image index was accepted"; fi
rm -f "${TMPDIR:-/tmp}/index.$$.json"
if python3 image_pull.py /no/such/file >/dev/null 2>&1; then fail "missing file accepted"; fi
if python3 image_pull.py fake/manifest-ml-v1.json --read-fraction 2 >/dev/null 2>&1; then fail "read fraction above 1 accepted"; fi
echo "PASS: fixture numbers, warnings, advice and refusals are as expected"
