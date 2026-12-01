#!/usr/bin/env bash
# PASS when kubelet on k8s-w1 uses /var/lib/kubelet/config.yaml, is active and the node is Ready.
# Status: not run.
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

# Single quotes on purpose: pidof runs on the node.
# shellcheck disable=SC2016
cmdline="$("$SSH" "$NODE" -- bash -c 'tr "\0" " " </proc/"$(pidof kubelet)"/cmdline' 2>/dev/null || true)"
[[ -n "$cmdline" ]] || fail "kubelet is not running on $NODE"
[[ "$cmdline" == *"--config=/var/lib/kubelet/config.yaml"* ]] || fail "kubelet is not started with --config=/var/lib/kubelet/config.yaml"
wait_for "${VERIFY_TIMEOUT:-90}" ready || fail "node $NODE is not Ready"
"$SSH" "$NODE" -- systemctl is-active --quiet kubelet || fail "kubelet is not active"
pass "kubelet uses the right config and $NODE is Ready"
