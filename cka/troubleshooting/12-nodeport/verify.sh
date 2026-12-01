#!/usr/bin/env bash
# PASS when Service web uses TCP and serves HTTP to the client. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-12

proto="$(kc -n "$NS" get svc web -o jsonpath='{.spec.ports[0].protocol}' 2>/dev/null)" || fail "service web not found in $NS"
[[ "$proto" == "TCP" ]] || fail "service web port protocol is $proto, HTTP needs TCP"
# Called through wait_for.
# shellcheck disable=SC2317
http_ok() {
  local out
  out="$(kc -n "$NS" exec client -- wget -qO- -T 3 http://web 2>/dev/null)" || return 1
  [[ "$out" == *"Welcome to nginx"* ]]
}
wait_for "${VERIFY_TIMEOUT:-30}" http_ok || fail "http://web does not answer"
pass "web serves HTTP over TCP"
