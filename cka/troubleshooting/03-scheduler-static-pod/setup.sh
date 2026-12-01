#!/usr/bin/env bash
# Breaks the kube-scheduler static pod on k8s-cp (wrong --kubeconfig path), then creates a pod
# that stays Pending. Backup: /root/cka-ts-03/kube-scheduler.yaml.bak on k8s-cp. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"
NS=cka-ts-03

# Called through wait_for.
# shellcheck disable=SC2317
scheduler_down() {
  [[ "$(kc -n kube-system get pod kube-scheduler-k8s-cp -o jsonpath='{.status.containerStatuses[0].ready}')" != "true" ]]
}

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
mkdir -p /root/cka-ts-03
[ -f /root/cka-ts-03/kube-scheduler.yaml.bak ] || cp /etc/kubernetes/manifests/kube-scheduler.yaml /root/cka-ts-03/kube-scheduler.yaml.bak
sed -i 's#- --kubeconfig=/etc/kubernetes/scheduler.conf#- --kubeconfig=/etc/kubernetes/scheduler.config#' /etc/kubernetes/manifests/kube-scheduler.yaml
EOF
echo "Waiting for kube-scheduler to fail (the kubelet rereads manifests about every 20s)..."
wait_for 180 scheduler_down || fail "kube-scheduler still Ready after 180s"

ensure_ns "$NS"
kc -n "$NS" run web --image=nginx:1.27.3 --dry-run=client -o yaml | kc apply -f -
kc -n "$NS" get pods
