#!/usr/bin/env bash
# Integration for B93: unit suite, the AKS ladder table, a linear table, and a bad ConfigMap that fails with the expected codes. No cluster.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_dns_scale.py" >/dev/null 2>&1 || fail "unit tests"
ladder="$(python3 "$HERE/dns_scale.py" "$HERE/fake/aks-ladder.yaml" --nodes 1,10,100 --cores-per-node 4)" || fail "ladder should exit 0"
grep -qE '^ +1 +4 +2$' <<<"$ladder" || fail "1 node should give 2 replicas"
grep -qE '^ +10 +40 +3$' <<<"$ladder" || fail "10 nodes should give 3 replicas"
grep -qE '^ +100 +400 +5$' <<<"$ladder" || fail "100 nodes should give 5 replicas"
lin="$(python3 "$HERE/dns_scale.py" "$HERE/fake/linear.yaml" --nodes 1,10,100,500 --cores-per-node 4)" || fail "linear should exit 0"
grep -qE '^ +10 +40 +2$' <<<"$lin" || fail "linear 10 nodes should give the min of 2"
grep -qE '^ +100 +400 +7$' <<<"$lin" || fail "linear 100 nodes should give 7"
grep -qE '^ +500 +2000 +32$' <<<"$lin" || fail "linear 500 nodes should give 32"
bad="$(python3 "$HERE/dns_scale.py" "$HERE/fake/bad.yaml" || true)"
for code in unknown-key max-below-min; do grep -q "$code" <<<"$bad" || fail "bad fixture should show $code"; done
if python3 "$HERE/dns_scale.py" "$HERE/fake/bad.yaml" >/dev/null; then fail "bad fixture should exit 1"; fi
echo "PASS: unit tests, ladder table, linear table, bad ConfigMap"
