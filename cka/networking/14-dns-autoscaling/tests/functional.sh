#!/usr/bin/env bash
# Functional for B93: the learner's what-if. Halve nodesPerReplica on a scratch copy and see the replica count at 100 nodes go from 7 to 13.
# Status: run on the work Mac (a file only, no cluster).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
S="$(mktemp -d "${TMPDIR:-/tmp}/dnsscale.XXXXXX")"
trap 'rm -rf "$S"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
sed 's/"nodesPerReplica":16/"nodesPerReplica":8/' "$HERE/fake/linear.yaml" > "$S/c.yaml"
before="$(python3 "$HERE/dns_scale.py" "$HERE/fake/linear.yaml" --nodes 100 | awk '$1==100 {print $3}')"
after="$(python3 "$HERE/dns_scale.py" "$S/c.yaml" --nodes 100 | awk '$1==100 {print $3}')"
[[ "$before" == 7 ]] || fail "before should be 7, got $before"
[[ "$after" == 13 ]] || fail "after should be 13, got $after"
if python3 "$HERE/dns_scale.py" "$HERE/fake/linear.yaml" --nodes abc >/dev/null; then fail "bad --nodes should fail"; fi
echo "PASS: halving nodesPerReplica moves 100 nodes from 7 to 13 replicas"
