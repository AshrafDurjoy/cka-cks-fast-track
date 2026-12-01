#!/usr/bin/env bash
# Status: not run
# Removes the namespace. Set RESET_ADDONS=1 to also remove MetalLB.
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
METALLB_VERSION=v0.14.9

kc delete ns cka-net-03 --ignore-not-found
if [[ "${RESET_ADDONS:-0}" == "1" ]]; then
  kc delete -f "https://raw.githubusercontent.com/metallb/metallb/${METALLB_VERSION}/config/manifests/metallb-native.yaml" --ignore-not-found
fi
