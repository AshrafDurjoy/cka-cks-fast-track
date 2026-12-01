#!/usr/bin/env bash
# PASS when kube-apiserver runs with --profiling=false and kube-bench agrees. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-04
HERE="$(cd "$(dirname "$0")" && pwd)"

kc get ns "$NS" >/dev/null 2>&1 || fail "namespace $NS missing, run setup.sh"

flag=$(apiserver get-flag profiling)
[[ "$flag" == "false" ]] || fail "--profiling is '${flag:-unset}' in $APISERVER_MANIFEST"

kc get --raw /readyz >/dev/null 2>&1 || fail "apiserver is not ready"
if kc get --raw /debug/pprof/ >/dev/null 2>&1; then
  fail "/debug/pprof/ still answers, the running apiserver has not picked up the flag"
fi

out=$(rerun_job "$NS" kube-bench-master "$HERE/kube-bench-job.yaml") || fail "kube-bench job did not complete"
grep -Eq '^\[PASS\] 1\.2\.[0-9]+ Ensure that the --profiling argument is set to false' <<<"$out" \
  || fail "kube-bench does not report PASS for apiserver --profiling"
pass "apiserver profiling disabled, /debug/pprof gone, kube-bench PASS"
