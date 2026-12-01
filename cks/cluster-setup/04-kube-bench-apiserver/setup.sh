#!/usr/bin/env bash
# Starting state: kube-apiserver runs with profiling enabled (the upstream default). Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-04
SCENARIO=cks-cs-04
HERE="$(cd "$(dirname "$0")" && pwd)"

ensure_ns "$NS"
backup_once "$CP_NODE" "$APISERVER_MANIFEST" "$SCENARIO"
apiserver del-flag profiling
wait_apiserver
echo "running kube-bench (targets master,etcd) on $CP_NODE, FAIL lines:"
rerun_job "$NS" kube-bench-master "$HERE/kube-bench-job.yaml" | grep -E '^\[FAIL\]' || true
