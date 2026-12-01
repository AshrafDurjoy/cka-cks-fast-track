#!/usr/bin/env bash
# Reference solution: turn kubelet anonymous auth off and restart the kubelet. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-03
HERE="$(cd "$(dirname "$0")" && pwd)"

kubelet_config "$CP_NODE" set authentication.anonymous.enabled false
restart_kubelet "$CP_NODE"
rerun_job "$NS" kube-bench-node "$HERE/kube-bench-job.yaml" | grep -Ei 'anonymous-auth' || true
