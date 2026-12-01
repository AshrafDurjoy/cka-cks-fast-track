#!/usr/bin/env bash
# PASS when the API server certificate was renewed after setup, the expiry report was saved, and the API answers. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

before="$("$SSH" k8s-cp -- cat /root/cka-ca-04.before 2>/dev/null)" || fail "run setup.sh first"
now="$("$SSH" k8s-cp -- openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -startdate | cut -d= -f2)"
b="$(date -j -f "%b %e %T %Y %Z" "$before" +%s 2>/dev/null || date -d "$before" +%s)"
n="$(date -j -f "%b %e %T %Y %Z" "$now" +%s 2>/dev/null || date -d "$now" +%s)"
(( n > b )) || fail "apiserver.crt notBefore ($now) is not newer than before setup ($before): not renewed"
"$SSH" k8s-cp -- test -s /root/cert-expiry.txt || fail "save the expiry report: kubeadm certs check-expiration > /root/cert-expiry.txt"
"$SSH" k8s-cp -- grep -q apiserver /root/cert-expiry.txt || fail "/root/cert-expiry.txt does not look like the kubeadm report"
# Called through wait_for.
# shellcheck disable=SC2317
api_ok() { kc get --raw /readyz >/dev/null 2>&1; }
wait_for "${VERIFY_TIMEOUT:-90}" api_ok || fail "API server not ready (restart the static pod after renewing)"
pass "apiserver certificate renewed ($now) and API healthy"
