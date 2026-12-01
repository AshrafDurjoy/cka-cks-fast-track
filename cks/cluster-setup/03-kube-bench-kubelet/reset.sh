#!/usr/bin/env bash
# Restore the original kubelet config on k8s-cp and remove the namespace. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
SCENARIO=cks-cs-03
restore_backup "$CP_NODE" "$KUBELET_CONFIG" "$SCENARIO"
restart_kubelet "$CP_NODE"
kc delete ns cks-cs-03 --ignore-not-found --wait=false
