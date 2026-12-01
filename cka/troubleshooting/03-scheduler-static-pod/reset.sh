#!/usr/bin/env bash
# Restores the scheduler manifest from backup and deletes the namespace. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
if [ -f /root/cka-ts-03/kube-scheduler.yaml.bak ]; then
  cp /root/cka-ts-03/kube-scheduler.yaml.bak /etc/kubernetes/manifests/kube-scheduler.yaml
  rm -rf /root/cka-ts-03
  echo "scheduler manifest restored"
fi
EOF
kc delete ns cka-ts-03 --ignore-not-found --wait=false
