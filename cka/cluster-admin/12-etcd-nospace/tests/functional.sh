#!/usr/bin/env bash
# Functional for B84 on the M1: read the real etcd of the kubeadm lab (labs/kubeadm, started with up.sh) through etcdctl inside the
# etcd static pod, and run the checker on the real output. A fresh lab is small, so the expected state is OK (exit 0); the test then
# feeds the same real output with a tiny quota (1 MiB) to prove the checker would have raised the alarm path. Nothing is changed in
# the cluster: etcdctl endpoint status and alarm list are read only. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
CTX="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
POD="${ETCD_POD:-etcd-k8s-cp}"      # static pod name is etcd-<node name>, from memory
fail() { echo "FAIL: $1" >&2; exit 1; }
OUT="$(mktemp -d "${TMPDIR:-/tmp}/etcdspace.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
ctl() { kubectl --context "$CTX" -n kube-system exec "$POD" -- etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert /etc/kubernetes/pki/etcd/ca.crt --cert /etc/kubernetes/pki/etcd/server.crt --key /etc/kubernetes/pki/etcd/server.key "$@"; }
ctl endpoint status -w json > "$OUT/status.json" || fail "cannot read etcd status from $POD (is the kubeadm lab up? pod name?)"
ctl alarm list > "$OUT/alarms.txt" || fail "cannot read alarms"
python3 "$HERE/etcd_space.py" --alarms "$OUT/alarms.txt" < "$OUT/status.json" > "$OUT/real.txt" || fail "a fresh lab should read OK: $(cat "$OUT/real.txt")"
grep -q 'etcd state: OK' "$OUT/real.txt" || fail "unexpected state: $(head -1 "$OUT/real.txt")"
rc=0; python3 "$HERE/etcd_space.py" --quota-bytes 1048576 < "$OUT/status.json" > "$OUT/tiny.txt" || rc=$?
[[ $rc -eq 2 ]] || fail "with a 1 MiB quota the same database should read NOSPACE (exit 2), got $rc"
grep -q 'etcdctl compact' "$OUT/tiny.txt" || fail "no recovery plan printed"
echo "PASS: real etcd output parses, a fresh lab is OK, and a tiny quota would take the recovery path"
