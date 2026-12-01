#!/usr/bin/env bash
# Advertise 4 fake GPUs on the node through the status subresource, the same way a device plugin would. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
GPU_NODE="${GPU_NODE:-cka-worker2}"

kc label node "$GPU_NODE" accelerator=gpu --overwrite
# "/" in the resource name is written as "~1" in a JSON patch path.
kc patch node "$GPU_NODE" --subresource=status --type=json \
  -p '[{"op":"add","path":"/status/capacity/nvidia.com~1gpu","value":"4"}]'
kc get node "$GPU_NODE" -o jsonpath='{.status.allocatable.nvidia\.com/gpu}{"\n"}'
