#!/usr/bin/env bash
# Remove the pods, the second scheduler and the fake GPUs. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"

kc delete ns gpu-binpack-01 --ignore-not-found --wait=false
kc delete -f "$HERE/gpu-pack-scheduler.yaml" --ignore-not-found >/dev/null 2>&1 || true
for n in cka-worker cka-worker2; do
  kc patch node "$n" --subresource=status --type=json \
    -p '[{"op":"remove","path":"/status/capacity/nvidia.com~1gpu"}]' >/dev/null 2>&1 || true
  kc label node "$n" accelerator- >/dev/null 2>&1 || true
done
echo "reset done"
