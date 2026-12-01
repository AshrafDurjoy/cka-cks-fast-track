#!/usr/bin/env bash
# Starting state: kubelet on k8s-cp allows anonymous requests. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-03
SCENARIO=cks-cs-03
HERE="$(cd "$(dirname "$0")" && pwd)"

ensure_ns "$NS"
backup_once "$CP_NODE" "$KUBELET_CONFIG" "$SCENARIO"
kubelet_config "$CP_NODE" set authentication.anonymous.enabled true
restart_kubelet "$CP_NODE"
echo "kubelet on $CP_NODE now has authentication.anonymous.enabled=true"
echo "running kube-bench (targets node) on $CP_NODE, FAIL lines:"
rerun_job "$NS" kube-bench-node "$HERE/kube-bench-job.yaml" | grep -E '^\[FAIL\]' || true
