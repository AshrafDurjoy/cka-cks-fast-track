#!/usr/bin/env bash
# Test for scenario 03. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-03

cmd=$(kc -n kube-system get pod "kube-apiserver-$KIND_CP" -o jsonpath='{.spec.containers[0].command}')
[[ "$cmd" == *"--encryption-provider-config="* ]] || fail "kube-apiserver has no --encryption-provider-config flag"

etcd_get() {
  kc -n kube-system exec "etcd-$KIND_CP" -- etcdctl \
    --endpoints=https://127.0.0.1:2379 \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key \
    get "$1"
}

raw=$(etcd_get "/registry/secrets/$NS/db-creds" | LC_ALL=C tr -c '[:print:]\n' '.') || fail "etcdctl get failed"
[ -n "$raw" ] || fail "secret $NS/db-creds not found in etcd"
grep -q 'S3cr3t-Plain-Text' <<<"$raw" && fail "db-creds is still stored in plain text; rewrite existing secrets"
grep -q 'k8s:enc:aescbc:v1:' <<<"$raw" || fail "db-creds is not stored with the aescbc provider"

# A secret written now must also be encrypted.
kc -n "$NS" create secret generic verify-probe --from-literal=k=probe-plain-value --dry-run=client -o yaml | kc apply -f - >/dev/null
raw2=$(etcd_get "/registry/secrets/$NS/verify-probe" | LC_ALL=C tr -c '[:print:]\n' '.') || fail "etcdctl get failed"
kc -n "$NS" delete secret verify-probe --ignore-not-found >/dev/null
grep -q 'probe-plain-value' <<<"$raw2" && fail "new secrets are stored in plain text"

[ "$(kc -n "$NS" get secret db-creds -o jsonpath='{.data.password}' | base64 -d)" = "S3cr3t-Plain-Text" ] \
  || fail "db-creds cannot be read back through the API"
pass "secrets encrypted at rest with aescbc"
