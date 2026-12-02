#!/usr/bin/env bash
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns cka-wl-07 --ignore-not-found --wait=false
for node in cka-worker cka-worker2; do
  kc patch node "$node" --subresource=status --type=json \
    -p '[{"op":"remove","path":"/status/capacity/nvidia.com~1gpu"}]' >/dev/null 2>&1 || true
  kc label node "$node" accelerator- >/dev/null 2>&1 || true
done
