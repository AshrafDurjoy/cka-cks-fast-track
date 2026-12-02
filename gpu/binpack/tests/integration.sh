#!/usr/bin/env bash
# Integration test: the real kube-scheduler image runs our gpu-pack config against a real API server,
# and a pod that asks for schedulerName gpu-pack gets a node. Needs kind-cka. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
NS=gpu-binpack-it

kc apply -f "$HERE/01-fragmentation/gpu-pack-scheduler.yaml" >/dev/null
kc -n kube-system rollout status deploy/gpu-pack-scheduler --timeout=120s >/dev/null \
  || fail "gpu-pack scheduler did not become Ready (check its logs for a config error)"
ensure_ns "$NS"
kc -n "$NS" run probe --image=busybox:1.36.1 --restart=Never \
  --overrides='{"spec":{"schedulerName":"gpu-pack"}}' -- sleep 60 >/dev/null
for _ in $(seq 30); do
  node="$(kc -n "$NS" get pod probe -o jsonpath='{.spec.nodeName}')"
  [[ -n "$node" ]] && break
  sleep 2
done
kc delete ns "$NS" --wait=false >/dev/null
[[ -n "${node:-}" ]] || fail "pod with schedulerName gpu-pack was never bound to a node"
pass "gpu-pack scheduler is running and binds pods (probe went to $node)"
