#!/usr/bin/env bash
# Breaks the kubelet on k8s-w1: the systemd drop-in points --config at a file that does not exist.
# Takes a backup of the drop-in first (/root/cka-ts-02/). Status: not run.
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

"$SSH" "$NODE" -- bash -s <<'EOF'
set -euo pipefail
dropin="$(systemctl show kubelet -p DropInPaths --value | tr ' ' '\n' | grep '10-kubeadm.conf' | head -1)"
[ -n "$dropin" ] || { echo "10-kubeadm.conf drop-in not found" >&2; exit 1; }
mkdir -p /root/cka-ts-02
echo "$dropin" >/root/cka-ts-02/dropin.path
[ -f /root/cka-ts-02/10-kubeadm.conf.bak ] || cp "$dropin" /root/cka-ts-02/10-kubeadm.conf.bak
sed -i 's#--config=/var/lib/kubelet/config.yaml#--config=/var/lib/kubelet/kubelet-config.yaml#' "$dropin"
systemctl daemon-reload
systemctl restart kubelet || true
EOF
echo "kubelet on $NODE now points at the wrong config file. Waiting for NotReady..."
wait_for 180 not_ready || fail "$NODE still Ready after 180s"
kc get nodes
