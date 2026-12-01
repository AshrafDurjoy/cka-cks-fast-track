#!/usr/bin/env bash
# PASS when the API server is ready and runs with --authorization-mode=Node,RBAC. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"

# Called through wait_for.
# shellcheck disable=SC2317
api_ready() {
  [[ "$(kc get --raw /readyz --request-timeout=5s 2>/dev/null)" == "ok" ]]
}

wait_for "${VERIFY_TIMEOUT:-180}" api_ready || fail "API server /readyz is not ok"
cmd="$(kc -n kube-system get pod kube-apiserver-k8s-cp -o jsonpath='{.spec.containers[0].command}')"
[[ "$cmd" == *"--authorization-mode=Node,RBAC"* ]] || fail "API server is not running with --authorization-mode=Node,RBAC"
kc auth can-i list pods --as system:anonymous -n default >/dev/null 2>&1 && fail "anonymous can list pods: authorization is too open"
pass "API server ready with Node,RBAC authorization"
