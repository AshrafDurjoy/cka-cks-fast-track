#!/usr/bin/env bash
# Remove the fake GPUs, the label and the namespace. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-fake-01
GPU_NODE="${GPU_NODE:-cka-worker2}"

kc delete ns "$NS" --ignore-not-found --wait=false
kc patch node "$GPU_NODE" --subresource=status --type=json \
  -p '[{"op":"remove","path":"/status/capacity/nvidia.com~1gpu"}]' 2>/dev/null || true
kc label node "$GPU_NODE" accelerator- 2>/dev/null || true
echo "reset done"
