#!/usr/bin/env bash
# Reference solution: snapshot, delete, restore to a new data dir, switch the static pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"
NS=cka-ca-01

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
export ETCDCTL_API=3
mkdir -p /opt/backup
etcdctl snapshot save /opt/backup/etcd.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
etcdctl snapshot status /opt/backup/etcd.db -w table
EOF

kc delete ns "$NS" --wait=true

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
export ETCDCTL_API=3
rm -rf /var/lib/etcd-restore.old
[ -d /var/lib/etcd-restore ] && mv /var/lib/etcd-restore /var/lib/etcd-restore.old
etcdctl snapshot restore /opt/backup/etcd.db --data-dir /var/lib/etcd-restore
cp /etc/kubernetes/manifests/etcd.yaml /root/etcd.yaml.before-restore
sed -i 's#path: /var/lib/etcd$#path: /var/lib/etcd-restore#' /etc/kubernetes/manifests/etcd.yaml
grep -n "etcd-restore" /etc/kubernetes/manifests/etcd.yaml
EOF

echo "Waiting for the kubelet to restart etcd and the API server..."
# Called through wait_for.
# shellcheck disable=SC2317
api_ok() { kc get --raw /readyz >/dev/null 2>&1; }
wait_for 180 api_ok || fail "API server did not come back"
kc -n "$NS" get configmap keep -o yaml
