#!/usr/bin/env bash
# PASS when model runs only on the GPU node and that node repels pods without a toleration. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-15
GPU_NODE="${GPU_NODE:-cka-worker2}"

kc -n "$NS" rollout status deploy/model --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "model is not running (Pending?)"
node="$(kc -n "$NS" get pod -l app=model -o jsonpath='{.items[0].spec.nodeName}')"
[[ "$node" == "$GPU_NODE" ]] || fail "model runs on $node, want $GPU_NODE"
taint="$(kc get node "$GPU_NODE" -o jsonpath='{range .spec.taints[*]}{.key}={.value}:{.effect}{"\n"}{end}')"
[[ "$taint" == *"accelerator=gpu:NoSchedule"* ]] || fail "$GPU_NODE has no accelerator=gpu:NoSchedule taint, so normal pods can land on it"
pass "model is on $GPU_NODE and the node is tainted"
