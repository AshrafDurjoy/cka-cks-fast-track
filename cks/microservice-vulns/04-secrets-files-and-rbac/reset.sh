#!/usr/bin/env bash
# Removes everything scenario 04 created. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
kc delete ns cks-mv-04 --ignore-not-found --wait=true
