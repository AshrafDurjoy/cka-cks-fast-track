#!/usr/bin/env bash
# Restore the original apiserver manifest and remove the namespace. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source-path=SCRIPTDIR source=../../_lab/kubeadm.sh
source "$(dirname "$0")/../../_lab/kubeadm.sh"
require_kubeadm_lab
SCENARIO=cks-cs-04
restore_backup "$CP_NODE" "$APISERVER_MANIFEST" "$SCENARIO"
wait_apiserver
kc delete ns cks-cs-04 --ignore-not-found --wait=false
