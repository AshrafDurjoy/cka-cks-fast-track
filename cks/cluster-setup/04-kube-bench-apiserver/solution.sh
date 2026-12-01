#!/usr/bin/env bash
# Reference solution: add --profiling=false to the apiserver static pod. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
NS=cks-cs-04
HERE="$(cd "$(dirname "$0")" && pwd)"

apiserver set-flag profiling false
wait_apiserver
rerun_job "$NS" kube-bench-master "$HERE/kube-bench-job.yaml" | grep -E 'profiling' || true
