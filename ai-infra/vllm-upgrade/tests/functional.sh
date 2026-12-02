#!/usr/bin/env bash
# Functional on kind with Argo Rollouts: v1 (20 ms) is stable; v2 adds 400 ms of delay; the Job analysis
# fails and the Rollout aborts, so stable stays v1. Needs tests/e2e.sh setup (controller, ConfigMap).
# Rollout status phrases are from memory, not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=vllm-upgrade
kc apply -f "$HERE/cpu-demo/rollout.yaml" >/dev/null
wait_for 180 bash -c "kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get rollout vllm-demo -o jsonpath='{.status.phase}' | grep -qx Healthy" \
  || fail "v1 never became Healthy"
kc -n "$NS" patch rollout vllm-demo --type json -p '[
  {"op":"replace","path":"/spec/template/spec/containers/0/env/0/value","value":"v2"},
  {"op":"replace","path":"/spec/template/spec/containers/0/env/1/value","value":"400"}]' >/dev/null
wait_for 300 bash -c "kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get rollout vllm-demo -o jsonpath='{.status.abort}' | grep -qx true" \
  || fail "slow v2 was not aborted"
kc -n "$NS" port-forward svc/vllm-demo-stable 18613:8000 >/dev/null 2>&1 &
PF=$!
trap 'kill $PF 2>/dev/null || true' EXIT
sleep 3
curl -fsS http://127.0.0.1:18613/health | grep -q '"version": "v1"' || fail "stable is not v1 after abort"
pass "slow v2 failed analysis and was aborted; stable still serves v1"
