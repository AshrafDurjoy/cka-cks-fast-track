#!/usr/bin/env bash
# PASS when the client gets the nginx page through Service web. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-11

kc -n "$NS" get svc web >/dev/null 2>&1 || fail "service web not found in $NS"
# Called through wait_for.
# shellcheck disable=SC2317
http_ok() {
  local out
  out="$(kc -n "$NS" exec client -- wget -qO- -T 3 http://web 2>/dev/null)" || return 1
  [[ "$out" == *"Welcome to nginx"* ]]
}
wait_for "${VERIFY_TIMEOUT:-30}" http_ok || fail "http://web does not answer (check the Service targetPort against the container port name)"
pass "web answers through the Service"
