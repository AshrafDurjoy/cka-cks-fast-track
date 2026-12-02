#!/usr/bin/env bash
# Run the gpu-pack scheduler, then recreate the GPU pods with schedulerName gpu-pack. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-binpack-01
HERE="$(cd "$(dirname "$0")" && pwd)"

kc apply -f "$HERE/gpu-pack-scheduler.yaml" >/dev/null
kc -n kube-system rollout status deploy/gpu-pack-scheduler --timeout=120s
kc -n "$NS" delete pod small-a small-b big --wait=true
for p in small-a:4 small-b:4 big:8; do
  SCHED=gpu-pack NAME="${p%%:*}" GPUS="${p##*:}" envsubst < "$HERE/pod.tmpl.yaml" | kc -n "$NS" apply -f -
  kc -n "$NS" wait --for=condition=Ready "pod/${p%%:*}" --timeout=60s
done
kc -n "$NS" get pods -o wide
