#!/usr/bin/env bash
# Functional test. PASS when the 8-GPU pod runs and both 4-GPU pods share one node. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-binpack-01

kc -n "$NS" wait --for=condition=Ready pod/big --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 \
  || fail "pod big (8 GPUs) is not Running: the free GPUs are split across nodes"
a="$(kc -n "$NS" get pod small-a -o jsonpath='{.spec.nodeName}')"
b="$(kc -n "$NS" get pod small-b -o jsonpath='{.spec.nodeName}')"
[[ -n "$a" && "$a" == "$b" ]] || fail "small-a ($a) and small-b ($b) should be packed onto one node"
sched="$(kc -n "$NS" get pod big -o jsonpath='{.spec.schedulerName}')"
[[ "$sched" == "gpu-pack" ]] || fail "big was placed by '$sched', want gpu-pack"
pass "small pods packed on $a, big pod runs on the other node"
