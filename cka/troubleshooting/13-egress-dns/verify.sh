#!/usr/bin/env bash
# PASS when client reaches web, intruder is still blocked, and default-deny still exists. Status: not run.
# Needs a CNI that enforces NetworkPolicy (see cka/troubleshooting/README.md).
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-13

kc -n "$NS" get networkpolicy default-deny-ingress >/dev/null 2>&1 || fail "default-deny-ingress was deleted; fix the allow policy instead"
# Called through wait_for.
# shellcheck disable=SC2317
client_ok() {
  local out
  out="$(kc -n "$NS" exec client -- wget -qO- -T 3 http://web 2>/dev/null)" || return 1
  [[ "$out" == *"Welcome to nginx"* ]]
}
wait_for "${VERIFY_TIMEOUT:-30}" client_ok || fail "client still cannot reach web"
if kc -n "$NS" exec intruder -- wget -qO- -T 3 http://web >/dev/null 2>&1; then
  fail "intruder can reach web: the allow rule is too wide"
fi
pass "client reaches web, intruder is blocked"
