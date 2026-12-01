#!/usr/bin/env bash
# Creates data worth saving. The task is snapshot, lose, restore. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
NS=cka-ca-01

ensure_ns "$NS"
kc -n "$NS" create configmap keep --from-literal=value=before-snapshot --dry-run=client -o yaml | kc -n "$NS" apply -f -
cat <<EOF
Task (on k8s-cp: labs/kubeadm/ssh.sh k8s-cp -- bash):
1. Take an etcd snapshot to /opt/backup/etcd.db. Find the endpoint and cert paths in /etc/kubernetes/manifests/etcd.yaml.
2. Simulate loss: kubectl delete ns $NS
3. Restore the snapshot into /var/lib/etcd-restore and point the etcd static pod at it.
4. Show that configmap $NS/keep is back.
EOF
