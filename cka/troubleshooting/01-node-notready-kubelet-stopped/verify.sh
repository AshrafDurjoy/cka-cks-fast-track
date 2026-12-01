#!/usr/bin/env bash
# PASS when kubelet on k8s-w1 is active and enabled and the node is Ready. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"
NODE=k8s-w1

# Called through wait_for.
# shellcheck disable=SC2317
ready() {
  [[ "$(kc get node "$NODE" -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')" == "True" ]]
}

"$SSH" "$NODE" -- systemctl is-active --quiet kubelet || fail "kubelet is not active on $NODE"
"$SSH" "$NODE" -- systemctl is-enabled --quiet kubelet || fail "kubelet is not enabled on $NODE (it will not survive a reboot)"
wait_for "${VERIFY_TIMEOUT:-90}" ready || fail "node $NODE is not Ready"
pass "kubelet running and enabled, $NODE Ready"
