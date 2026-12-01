#!/usr/bin/env bash
# PASS when the web rollout completes and both replicas are Ready. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-09

kc -n "$NS" get deploy web >/dev/null 2>&1 || fail "deployment web not found in $NS"
kc -n "$NS" rollout status deploy/web --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 \
  || fail "rollout of web is stuck (new pods never become Ready)"
ready="$(kc -n "$NS" get deploy web -o jsonpath='{.status.readyReplicas}')"
[[ "${ready:-0}" == "2" ]] || fail "web has ${ready:-0} ready replicas, want 2"
probe="$(kc -n "$NS" get deploy web -o jsonpath='{.spec.template.spec.containers[0].readinessProbe}')"
[[ -n "$probe" ]] || fail "readinessProbe was removed; fix it instead of deleting it"
pass "web rolled out with 2 ready replicas and a working readinessProbe"
