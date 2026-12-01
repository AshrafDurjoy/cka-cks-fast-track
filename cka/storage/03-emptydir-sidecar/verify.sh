#!/usr/bin/env bash
# PASS when pod web has a log-shipper sidecar that reads the app's log through a shared emptyDir. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-03

kc -n "$NS" wait --for=condition=Ready pod/web --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "pod web is not Ready"
names="$(kc -n "$NS" get pod web -o jsonpath='{.spec.containers[*].name}')"
[[ "$names" == *"log-shipper"* ]] || fail "pod web needs a container named log-shipper"
vtype="$(kc -n "$NS" get pod web -o jsonpath='{.spec.volumes[?(@.name=="logs")].emptyDir}')"
[[ -n "$vtype" ]] || fail "pod web needs an emptyDir volume named logs"
kc -n "$NS" exec web -c log-shipper -- wget -qO- -T 3 http://127.0.0.1 >/dev/null 2>&1 || true
# Called through wait_for.
# shellcheck disable=SC2317
shipped() { kc -n "$NS" logs web -c log-shipper --tail=50 2>/dev/null | grep -q 'GET / '; }
wait_for "${VERIFY_TIMEOUT:-30}" shipped || fail "log-shipper does not print the nginx access log"
pass "log-shipper streams the app's access log from the shared emptyDir"
