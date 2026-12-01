#!/usr/bin/env bash
# Remove everything this scenario created. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
kc delete ns cks-cs-02 --ignore-not-found --wait=false
