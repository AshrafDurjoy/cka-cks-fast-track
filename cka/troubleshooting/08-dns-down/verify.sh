#!/usr/bin/env bash
# PASS when pod client resolves the kubernetes Service by name. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-08

kc -n "$NS" get pod client >/dev/null 2>&1 || fail "pod client not found in $NS (run setup.sh)"
# Called through wait_for.
# shellcheck disable=SC2317
dns_ok() {
  kc -n "$NS" exec client -- nslookup -timeout=3 kubernetes.default.svc.cluster.local >/dev/null 2>&1
}
wait_for "${VERIFY_TIMEOUT:-30}" dns_ok || fail "client cannot resolve kubernetes.default.svc.cluster.local (check CoreDNS)"
ready="$(kc -n kube-system get deploy coredns -o jsonpath='{.status.readyReplicas}')"
pass "cluster DNS answers, CoreDNS ready replicas: ${ready:-0}"
