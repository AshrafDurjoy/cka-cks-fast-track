#!/usr/bin/env bash
# Breaks k8s-w1: kubelet stopped and disabled, so the node goes NotReady. Status: not run.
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
not_ready() {
  [[ "$(kc get node "$NODE" -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')" != "True" ]]
}

"$SSH" "$NODE" -- systemctl disable --now kubelet
echo "kubelet stopped on $NODE. Waiting for the node to go NotReady (about 40 to 60 seconds)..."
wait_for 180 not_ready || fail "$NODE still Ready after 180s"
kc get nodes
