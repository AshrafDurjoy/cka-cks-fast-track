#!/usr/bin/env bash
# PASS when web uses a zero-downtime strategy and was rolled back to nginx:1.27.3 after an update. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-01

kc -n "$NS" get deploy web >/dev/null 2>&1 || fail "deployment web not found in $NS"
surge="$(kc -n "$NS" get deploy web -o jsonpath='{.spec.strategy.rollingUpdate.maxSurge}')"
unavail="$(kc -n "$NS" get deploy web -o jsonpath='{.spec.strategy.rollingUpdate.maxUnavailable}')"
[[ "$surge" == "1" ]] || fail "maxSurge is '$surge', want 1"
[[ "$unavail" == "0" ]] || fail "maxUnavailable is '$unavail', want 0"
img="$(kc -n "$NS" get deploy web -o jsonpath='{.spec.template.spec.containers[0].image}')"
[[ "$img" == "nginx:1.27.3" ]] || fail "image is $img, want nginx:1.27.3 after the rollback"
rev="$(kc -n "$NS" get deploy web -o jsonpath='{.metadata.annotations.deployment\.kubernetes\.io/revision}')"
(( rev >= 3 )) || fail "revision is $rev: update to nginx:1.27.4 first, then roll back (want revision 3 or more)"
kc -n "$NS" rollout status deploy/web --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "rollout not complete"
pass "web rolled forward and back (revision $rev) with maxSurge 1, maxUnavailable 0"
