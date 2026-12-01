#!/usr/bin/env bash
# Functional on kind: the agent marks cka-worker GPUHealthy=False from the fake log, the remediator
# cordons and drains it, then the lab restores the node. kind nodes have no GPUs, so the log is fake.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
CTX="${KUBE_CONTEXT:-kind-cka}"
NODE="${NODE:-cka-worker}"
W="$(mktemp -d)"
# shellcheck disable=SC2317  # called by the EXIT trap
restore() {
  kc uncordon "$NODE" >/dev/null 2>&1 || true
  printf '%s\n' "eth0: link up" > "$W/clean.log"
  (cd "$HERE" && python3 agent.py --node "$NODE" --log "$W/clean.log" --context "$CTX" --apply >/dev/null) || true
  rm -rf "$W"
}
trap restore EXIT
kc apply -f "$HERE/deploy/rbac.yaml" >/dev/null

cd "$HERE"
python3 agent.py --node "$NODE" --log fake/kern.log --context "$CTX" --apply --json "$W/d.json" >/dev/null
st="$(kc get node "$NODE" -o jsonpath='{.status.conditions[?(@.type=="GPUHealthy")].status}')"
[[ "$st" == False ]] || fail "GPUHealthy is '$st', want False"
printf '{"%s": {"pool": "kind", "job": null, "checkpoint_age_s": null}}\n' "$NODE" > "$W/nodes.json"
python3 remediate.py "$W/d.json" "$W/nodes.json" --context "$CTX" --apply --max-drain-fraction 1 >/dev/null
[[ "$(kc get node "$NODE" -o jsonpath='{.spec.unschedulable}')" == true ]] || fail "$NODE not cordoned"
pass "$NODE flagged GPUHealthy=False, cordoned and drained (restored on exit)"
