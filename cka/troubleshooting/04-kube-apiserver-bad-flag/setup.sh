#!/usr/bin/env bash
# Breaks kube-apiserver on k8s-cp with a misspelled flag in its static pod manifest.
# Backup: /root/cka-ts-04/kube-apiserver.yaml.bak on k8s-cp. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

# Called through wait_for.
# shellcheck disable=SC2317
api_down() {
  ! kc get --raw /readyz --request-timeout=5s >/dev/null 2>&1
}

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
mkdir -p /root/cka-ts-04
[ -f /root/cka-ts-04/kube-apiserver.yaml.bak ] || cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/cka-ts-04/kube-apiserver.yaml.bak
sed -i 's#- --authorization-mode=Node,RBAC#- --authorization-modes=Node,RBAC#' /etc/kubernetes/manifests/kube-apiserver.yaml
EOF
echo "Waiting for the API server to go down..."
wait_for 180 api_down || fail "API server still answering after 180s"
echo "kubectl now fails. Diagnose from the node: labs/kubeadm/ssh.sh k8s-cp -- bash"
