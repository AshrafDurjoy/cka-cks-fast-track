#!/usr/bin/env bash
# PASS when a valid snapshot exists, etcd runs from the restored data dir, and the lost ConfigMap is back. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"
NS=cka-ca-01

"$SSH" k8s-cp -- test -s /opt/backup/etcd.db || fail "no snapshot at /opt/backup/etcd.db on k8s-cp"
"$SSH" k8s-cp -- env ETCDCTL_API=3 etcdctl snapshot status /opt/backup/etcd.db -w table >/dev/null 2>&1 \
  || fail "/opt/backup/etcd.db is not a valid etcd snapshot"
"$SSH" k8s-cp -- grep -q "path: /var/lib/etcd-restore" /etc/kubernetes/manifests/etcd.yaml \
  || fail "etcd static pod does not use the restored data dir /var/lib/etcd-restore"
# Called through wait_for.
# shellcheck disable=SC2317
api_ok() { kc get --raw /readyz >/dev/null 2>&1; }
wait_for "${VERIFY_TIMEOUT:-120}" api_ok || fail "API server not ready after the restore"
val="$(kc -n "$NS" get configmap keep -o jsonpath='{.data.value}' 2>/dev/null || true)"
[[ "$val" == "before-snapshot" ]] || fail "configmap $NS/keep is missing or wrong: the restore did not bring it back"
pass "snapshot valid, etcd restored, configmap keep is back"
