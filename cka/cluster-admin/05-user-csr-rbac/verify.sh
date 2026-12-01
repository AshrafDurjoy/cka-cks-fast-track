#!/usr/bin/env bash
# PASS when user jane authenticates with a CSR-issued certificate and can only read pods in cka-ca-05. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-05
KCFG="$HERE/jane.kubeconfig"

kc get csr jane >/dev/null 2>&1 || fail "CertificateSigningRequest jane not found"
[[ "$(kc get csr jane -o jsonpath='{.spec.signerName}')" == "kubernetes.io/kube-apiserver-client" ]] || fail "csr jane must use signer kubernetes.io/kube-apiserver-client"
[[ -n "$(kc get csr jane -o jsonpath='{.status.certificate}')" ]] || fail "csr jane is not approved and issued"
[[ -f "$KCFG" ]] || fail "write jane's kubeconfig to $KCFG"
who="$(kubectl --kubeconfig "$KCFG" auth whoami -o jsonpath='{.status.userInfo.username}' 2>/dev/null || true)"
[[ "$who" == "jane" ]] || fail "jane.kubeconfig does not authenticate as jane (got '$who')"
kubectl --kubeconfig "$KCFG" -n "$NS" get pods >/dev/null 2>&1 || fail "jane cannot list pods in $NS"
if [[ "$(kubectl --kubeconfig "$KCFG" -n "$NS" auth can-i delete pods 2>/dev/null || true)" == "yes" ]]; then
  fail "jane can delete pods: too much access"
fi
if kubectl --kubeconfig "$KCFG" -n default get pods >/dev/null 2>&1; then
  fail "jane can list pods in default: scope the binding to $NS"
fi
pass "jane authenticates by certificate and can only read pods in $NS"
