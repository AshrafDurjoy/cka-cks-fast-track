#!/usr/bin/env bash
# Removes the lab namespace. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cilium}"
kc delete ns cilium-lab --ignore-not-found
