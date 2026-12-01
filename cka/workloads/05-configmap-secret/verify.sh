#!/usr/bin/env bash
# PASS when pod app gets APP_MODE from a ConfigMap and the password as a file from a Secret. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-05

kc -n "$NS" get configmap app-config >/dev/null 2>&1 || fail "configmap app-config not found"
kc -n "$NS" get secret db-creds >/dev/null 2>&1 || fail "secret db-creds not found"
kc -n "$NS" wait --for=condition=Ready pod/app --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "pod app is not Ready"
mode="$(kc -n "$NS" exec app -- printenv APP_MODE 2>/dev/null || true)"
[[ "$mode" == "prod" ]] || fail "APP_MODE is '$mode', want prod from configmap app-config key mode"
pw="$(kc -n "$NS" exec app -- cat /etc/app/creds/password 2>/dev/null || true)"
[[ "$pw" == "changeme-demo" ]] || fail "/etc/app/creds/password missing or wrong (mount secret db-creds)"
if kc -n "$NS" exec app -- printenv | grep -q "changeme-demo"; then
  fail "the password is also in an environment variable; mount it as a file only"
fi
pass "config from ConfigMap env, password from Secret file"
