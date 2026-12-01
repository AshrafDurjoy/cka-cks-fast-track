#!/usr/bin/env bash
# PASS when the GPU node advertises 4 fake GPUs and all 3 trainer pods run on it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-fake-01
GPU_NODE="${GPU_NODE:-cka-worker2}"

cap="$(kc get node "$GPU_NODE" -o jsonpath='{.status.allocatable.nvidia\.com/gpu}')"
[[ "$cap" == "4" ]] || fail "$GPU_NODE allocatable nvidia.com/gpu is '${cap:-none}', want 4"
label="$(kc get node "$GPU_NODE" -o jsonpath='{.metadata.labels.accelerator}')"
[[ "$label" == "gpu" ]] || fail "$GPU_NODE has no accelerator=gpu label"
kc -n "$NS" rollout status deploy/trainer --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 \
  || fail "trainer is not fully ready (pods Pending for nvidia.com/gpu?)"
nodes="$(kc -n "$NS" get pod -l app=trainer -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort -u)"
[[ "$nodes" == "$GPU_NODE" ]] || fail "trainer pods run on: $(echo "$nodes" | tr '\n' ' '), want only $GPU_NODE"
pass "$GPU_NODE advertises 4 fake GPUs and runs all 3 trainer pods"
