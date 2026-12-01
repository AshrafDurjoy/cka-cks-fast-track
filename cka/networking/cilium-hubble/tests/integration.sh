#!/usr/bin/env bash
# Integration for B74: unit suites, the explainer on a fixture Hubble export through its command line, YAML parse and
# the install guard. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_hubble_explain.py" >/dev/null 2>&1 || fail "explainer tests"
python3 "$HERE/tests/test_manifests.py" >/dev/null 2>&1 || fail "manifest tests"
out="$(python3 "$HERE/hubble_explain.py" < "$HERE/fake/flows.jsonl")"
grep -q '4 flows read, 3 dropped' <<<"$out" || fail "counts changed: $out"
grep -q '2x cilium-lab/client-6d5f7 -> kube-system/coredns-7c65d UDP/53' <<<"$out" || fail "DNS drop not grouped"
grep -q 'DNS is blocked' <<<"$out" || fail "DNS drop not explained"
grep -q 'ingress is default deny' <<<"$out" || fail "ingress drop not explained"
if SKIP_RESOURCE_CHECK=1 "$HERE/install.sh" >/dev/null 2>&1; then fail "install ran unpinned"; fi
echo "PASS: fixture flows explained, manifests parse, install guard holds"
