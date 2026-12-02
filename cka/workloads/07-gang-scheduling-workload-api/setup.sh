#!/usr/bin/env bash
# Two nodes with 4 fake GPUs each (room for two 4-GPU pods). A 3-pod training job starts: two pods bind
# and hold 8 GPUs, the third waits forever. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-07
HERE="$(cd "$(dirname "$0")" && pwd)"

for node in cka-worker cka-worker2; do
  kc label node "$node" accelerator=gpu --overwrite >/dev/null
  kc patch node "$node" --subresource=status --type=json \
    -p '[{"op":"add","path":"/status/capacity/nvidia.com~1gpu","value":"4"}]' >/dev/null
done
ensure_ns "$NS"
for i in 0 1 2; do
  NAME="train-$i" envsubst < "$HERE/pod.tmpl.yaml" | kc -n "$NS" apply -f - >/dev/null
done
echo "Workload API resources on this cluster (use these group/version names in your fix):"
kc api-resources --api-group=scheduling.k8s.io
echo "Task: two training pods hold 8 GPUs while the third can never start. Make the 3 pods schedule all together or not at all."
