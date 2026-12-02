#!/usr/bin/env bash
# Integration for B88: unit suite, then the command line on the fixture usage file (four workloads: a wasteful API, a worker that was OOM
# killed, a spiky batch job on a short window, an already tuned service), the node and price options, and refusal of bad input.
# No cluster, no metrics store. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_rightsize.py" >/dev/null 2>&1 || fail "unit tests"
cd "$HERE"

out="$(python3 rightsize.py fake/usage.json --node-cpu 4 --node-memory-gib 16 --price-cpu-hour 0.03 --price-gib-hour 0.004)"
grep -q 'shop/api (app, 6 replicas, Burstable now' <<<"$out" || fail "api header"
grep -q 'requests: {cpu: 140m, memory: 208Mi}' <<<"$out" || fail "api recommendation changed"
grep -q 'CPU request 1000m is 8 times the p95 use: over-provisioned' <<<"$out" || fail "waste finding missing"
grep -q 'shop/worker (app, 2 replicas, Guaranteed now' <<<"$out" || fail "worker QoS class"
grep -q 'OOM killed 3 time(s) at its limit' <<<"$out" || fail "OOM understatement finding missing"
grep -q 'requests: {cpu: 550m, memory: 640Mi}' <<<"$out" || fail "worker should ask for more memory than the limit it hit"
grep -q 'data/batch .*confidence low' <<<"$out" || fail "short window not low confidence"
grep -q 'CPU use is spiky' <<<"$out" || fail "spiky finding missing"
# the already tuned service has no findings: its block is followed directly by the blank line before the totals
python3 - "$out" <<'PY' || fail "the tuned service should have no findings"
import sys
blocks = sys.argv[1].split("\nshop/tuned")[1].split("\n\n")[0].splitlines()
assert not [l for l in blocks if l.startswith("  - ")], blocks
PY
grep -q 'requested now: 7.8 cores, 8.2 GiB. recommended: 2.6 cores, 3.6 GiB' <<<"$out" || fail "totals changed"
grep -q 'about 1 node(s) could be removed' <<<"$out" || fail "nodes line"
grep -q 'estimated saving at the prices you gave: 128 per month' <<<"$out" || fail "saving line"

plain="$(python3 rightsize.py fake/usage.json)"
if grep -q 'estimated saving' <<<"$plain"; then fail "money shown without prices"; fi
if grep -q 'node(s) could be removed' <<<"$plain"; then fail "nodes shown without node sizes"; fi
python3 rightsize.py fake/usage.json --cpu-limit multiple | grep -q 'limits: {memory: 208Mi, cpu: ' || fail "cpu limit policy not applied"

if python3 rightsize.py /no/such/file >/dev/null 2>&1; then fail "missing file accepted"; fi
printf '{"a":1}' > "${TMPDIR:-/tmp}/bad-usage.$$.json"
if python3 rightsize.py "${TMPDIR:-/tmp}/bad-usage.$$.json" >/dev/null 2>&1; then rm -f "${TMPDIR:-/tmp}/bad-usage.$$.json"; fail "a JSON object accepted"; fi
rm -f "${TMPDIR:-/tmp}/bad-usage.$$.json"
echo "PASS: fixture recommendations, findings, totals and refusals are as expected"
