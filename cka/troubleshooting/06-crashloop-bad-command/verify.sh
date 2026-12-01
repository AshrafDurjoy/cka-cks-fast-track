#!/usr/bin/env bash
# PASS when the worker rollout completes and no container is restarting. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-06

kc -n "$NS" get deploy worker >/dev/null 2>&1 || fail "deployment worker not found in $NS"
kc -n "$NS" rollout status deploy/worker --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 \
  || fail "worker never becomes Ready (check logs --previous and the command)"
waiting="$(kc -n "$NS" get pods -l app=worker -o jsonpath='{.items[*].status.containerStatuses[*].state.waiting.reason}')"
[[ -z "$waiting" ]] || fail "worker containers are waiting: $waiting"
cmd="$(kc -n "$NS" get deploy worker -o jsonpath='{.spec.template.spec.containers[0].command}')"
[[ "$cmd" == *"sleep"* ]] || fail "worker must keep running its sleep loop; fix the command, do not delete it"
pass "worker is Running and stable"
