#!/usr/bin/env bash
# PASS when kubelet anonymous auth is off on k8s-cp and kube-bench agrees. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-03
HERE="$(cd "$(dirname "$0")" && pwd)"

kc get ns "$NS" >/dev/null 2>&1 || fail "namespace $NS missing, run setup.sh"

anon=$(kubelet_config "$CP_NODE" get authentication.anonymous.enabled)
[[ "$anon" == "false" ]] || fail "authentication.anonymous.enabled is '$anon' in $KUBELET_CONFIG on $CP_NODE"

on "$CP_NODE" systemctl is-active --quiet kubelet || fail "kubelet is not active on $CP_NODE"

code=$(on "$CP_NODE" curl -sk -o /dev/null -w '%{http_code}' https://127.0.0.1:10250/pods || true)
[[ "$code" == "401" ]] || fail "anonymous GET https://127.0.0.1:10250/pods returned $code, want 401"

out=$(rerun_job "$NS" kube-bench-node "$HERE/kube-bench-job.yaml") || fail "kube-bench job did not complete"
grep -Eq '^\[PASS\] [0-9.]+ Ensure that the (--)?anonymous-auth argument is set to false' <<<"$out" \
  || fail "kube-bench does not report PASS for kubelet anonymous-auth"
pass "kubelet anonymous auth disabled, kubelet returns 401, kube-bench PASS"
