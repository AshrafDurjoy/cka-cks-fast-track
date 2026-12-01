#!/usr/bin/env bash
# PASS when Service api has endpoints and answers HTTP from the client pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-05

kc -n "$NS" get svc api >/dev/null 2>&1 || fail "service api not found in $NS"
eps="$(kc -n "$NS" get endpointslices -l kubernetes.io/service-name=api -o jsonpath='{.items[*].endpoints[*].addresses[*]}')"
[[ -n "$eps" ]] || fail "service api has no endpoints (check the selector)"
# Called through wait_for.
# shellcheck disable=SC2317
http_ok() {
  local out
  out="$(kc -n "$NS" exec client -- wget -qO- -T 3 http://api 2>/dev/null)" || return 1
  [[ "$out" == *"Welcome to nginx"* ]]
}
wait_for "${VERIFY_TIMEOUT:-30}" http_ok || fail "endpoints exist but http://api does not answer (check targetPort)"
pass "api has endpoints ($eps) and serves HTTP"
