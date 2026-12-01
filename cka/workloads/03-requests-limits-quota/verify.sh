#!/usr/bin/env bash
# PASS when shop runs 2 ready replicas inside the namespace quota. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-03

kc -n "$NS" get resourcequota team-quota >/dev/null 2>&1 || fail "resourcequota team-quota was removed; work within it"
hard="$(kc -n "$NS" get resourcequota team-quota -o jsonpath='{.spec.hard.limits\.cpu}')"
[[ "$hard" == "1" ]] || fail "team-quota limits.cpu was changed to $hard; keep it at 1"
kc -n "$NS" rollout status deploy/shop --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "shop is not fully rolled out"
ready="$(kc -n "$NS" get deploy shop -o jsonpath='{.status.readyReplicas}')"
[[ "${ready:-0}" == "2" ]] || fail "shop has ${ready:-0} ready replicas, want 2"
req="$(kc -n "$NS" get deploy shop -o jsonpath='{.spec.template.spec.containers[0].resources.requests.memory}')"
[[ -n "$req" ]] || fail "shop has no memory request in its own spec; set requests and limits explicitly"
pass "shop runs 2 replicas inside team-quota"
