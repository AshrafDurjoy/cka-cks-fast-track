#!/usr/bin/env bash
# Two nodes with 8 fake GPUs each. Two 4-GPU pods land one per node, so an 8-GPU pod stays Pending. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-binpack-01
HERE="$(cd "$(dirname "$0")" && pwd)"

for n in cka-worker cka-worker2; do
  kc label node "$n" accelerator=gpu --overwrite >/dev/null
  kc patch node "$n" --subresource=status --type=json \
    -p '[{"op":"add","path":"/status/capacity/nvidia.com~1gpu","value":"8"}]' >/dev/null
done
ensure_ns "$NS"
SCHED=default-scheduler NAME=small-a GPUS=4 envsubst < "$HERE/pod.tmpl.yaml" | kc -n "$NS" apply -f - >/dev/null
kc -n "$NS" wait --for=condition=Ready pod/small-a --timeout=60s >/dev/null
SCHED=default-scheduler NAME=small-b GPUS=4 envsubst < "$HERE/pod.tmpl.yaml" | kc -n "$NS" apply -f - >/dev/null
kc -n "$NS" wait --for=condition=Ready pod/small-b --timeout=60s >/dev/null
SCHED=default-scheduler NAME=big GPUS=8 envsubst < "$HERE/pod.tmpl.yaml" | kc -n "$NS" apply -f - >/dev/null
echo "Task: 8 GPUs are free in total but pod big (8 GPUs) is Pending. Make the cluster pack GPU pods so big can run."
