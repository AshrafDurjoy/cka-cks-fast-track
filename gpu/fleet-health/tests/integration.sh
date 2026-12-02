#!/usr/bin/env bash
# Integration for B56: fake kernel log -> agent (dry run, JSON out) -> remediate (dry run), plus an RMA
# case and all unit suites. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
cd "$HERE"

python3 agent.py --node gpu-a1 --log fake/kern.log --json "$W/d.json" > "$W/agent.out"
grep -q '"action": "drain"' "$W/agent.out" || fail "agent did not decide drain"
grep -q 'would run: kubectl --context kind-cka patch node gpu-a1 --subresource=status' "$W/agent.out" || fail "agent patch not printed"
printf '{"gpu-a1": {"pool": "h100", "job": null, "checkpoint_age_s": null}, "gpu-a2": {"pool": "h100", "job": null, "checkpoint_age_s": null}}\n' > "$W/nodes.json"
out="$(python3 remediate.py "$W/d.json" "$W/nodes.json")"
grep -q 'would run: kubectl --context kind-cka cordon gpu-a1' <<<"$out" || fail "no cordon: $out"
grep -q 'would run: kubectl --context kind-cka drain gpu-a1 --ignore-daemonsets' <<<"$out" || fail "no drain: $out"
printf '{"gpu-a2": {"action": "rma", "reasons": ["Xid 64: row remapping failure"]}}\n' > "$W/rma.json"
python3 remediate.py "$W/rma.json" "$W/nodes.json" | grep -q 'RMA request: node gpu-a2' || fail "no RMA ticket text"
for t in tests/test_health.py tests/test_agent.py tests/test_rbac.py; do
  python3 "$t" >/dev/null 2>&1 || fail "$t"
done
echo "PASS: kernel log to condition to cordon and drain plan, RMA text, RBAC"
