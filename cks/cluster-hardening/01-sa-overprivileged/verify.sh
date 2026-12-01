#!/usr/bin/env bash
# PASS when the app service account has no cluster-wide power and pods get no token. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-ch-01
SA="system:serviceaccount:${NS}:app"

kc get clusterrolebinding cks-ch-01-app-admin >/dev/null 2>&1 && fail "clusterrolebinding cks-ch-01-app-admin still exists"
[[ "$(kc auth can-i '*' '*' --as="$SA" 2>/dev/null || true)" == "no" ]] || fail "app can still do everything"
[[ "$(kc auth can-i list secrets -A --as="$SA" 2>/dev/null || true)" == "no" ]] || fail "app can list secrets cluster-wide"
[[ "$(kc -n "$NS" get sa app -o jsonpath='{.automountServiceAccountToken}')" == "false" ]] || fail "service account app still automounts its token"
kc -n "$NS" rollout status deploy/app --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "deployment app is not running"
pod="$(kc -n "$NS" get pod -l app=app -o jsonpath='{.items[0].metadata.name}')"
if kc -n "$NS" exec "$pod" -- ls /var/run/secrets/kubernetes.io/serviceaccount/token >/dev/null 2>&1; then
  fail "pod $pod still has a service account token mounted (restart it after the change)"
fi
pass "app has no cluster-admin binding and no mounted token"
