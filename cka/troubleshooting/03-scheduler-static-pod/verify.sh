#!/usr/bin/env bash
# PASS when kube-scheduler is Ready with the right kubeconfig and pod web in cka-ts-03 is Running.
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
NS=cka-ts-03

# Called through wait_for.
# shellcheck disable=SC2317
scheduler_ready() {
  [[ "$(kc -n kube-system get pod kube-scheduler-k8s-cp -o jsonpath='{.status.containerStatuses[0].ready}')" == "true" ]]
}
# shellcheck disable=SC2317
web_running() {
  [[ "$(kc -n "$NS" get pod web -o jsonpath='{.status.phase}')" == "Running" ]]
}

wait_for "${VERIFY_TIMEOUT:-120}" scheduler_ready || fail "kube-scheduler-k8s-cp is not Ready"
cmd="$(kc -n kube-system get pod kube-scheduler-k8s-cp -o jsonpath='{.spec.containers[0].command}')"
[[ "$cmd" == *"--kubeconfig=/etc/kubernetes/scheduler.conf"* ]] || fail "scheduler is not using /etc/kubernetes/scheduler.conf"
kc -n "$NS" get pod web >/dev/null 2>&1 || fail "pod web missing in $NS (run setup.sh)"
wait_for "${VERIFY_TIMEOUT:-120}" web_running || fail "pod web is not Running"
pass "scheduler healthy and pod web scheduled on $(kc -n "$NS" get pod web -o jsonpath='{.spec.nodeName}')"
