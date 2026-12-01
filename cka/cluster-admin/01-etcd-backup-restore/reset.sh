#!/usr/bin/env bash
# Removes the namespace and the snapshot. The cluster keeps running from /var/lib/etcd-restore,
# which is fine for the lab; rebuild with labs/kubeadm/down.sh and up.sh for a clean slate. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

kc delete ns cka-ca-01 --ignore-not-found
"$SSH" k8s-cp -- rm -f /opt/backup/etcd.db
