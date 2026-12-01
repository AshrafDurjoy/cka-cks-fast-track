#!/usr/bin/env bash
# Reference fix: label the node to attract, taint it to repel. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-15
GPU_NODE="${GPU_NODE:-cka-worker2}"

kc label node "$GPU_NODE" accelerator=gpu --overwrite
kc taint node "$GPU_NODE" accelerator=gpu:NoSchedule --overwrite
kc -n "$NS" rollout status deploy/model --timeout=120s
kc -n "$NS" get pod -l app=model -o wide
