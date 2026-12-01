#!/usr/bin/env bash
# Test for scenario 04. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-04
SA="system:serviceaccount:$NS:app"

can() { kc -n "$NS" auth can-i "$@" --as="$SA" 2>/dev/null || true; }
[ "$(can list secrets)" = "no" ] || fail "SA app can still list secrets"
[ "$(can watch secrets)" = "no" ] || fail "SA app can still watch secrets"
[ "$(can get secret/payroll-db)" = "no" ] || fail "SA app can still get secret payroll-db"
[ "$(can delete secret/api-key)" = "no" ] || fail "SA app can still delete secret api-key"
[ "$(can get secret/api-key)" = "yes" ] || fail "SA app cannot get secret api-key"

envrefs=$(kc -n "$NS" get deploy app -o jsonpath='{range .spec.template.spec.containers[*]}{.env[*].valueFrom.secretKeyRef.name}{.envFrom[*].secretRef.name}{end}')
[ -z "$envrefs" ] || fail "deployment still injects secrets via env: $envrefs"

vol=$(kc -n "$NS" get deploy app -o jsonpath='{.spec.template.spec.volumes[?(@.secret.secretName=="api-key")].name}')
[ -n "$vol" ] || fail "no volume of type secret for api-key"
mnt=$(kc -n "$NS" get deploy app -o jsonpath="{.spec.template.spec.containers[0].volumeMounts[?(@.name==\"$vol\")].mountPath}")
[ "$mnt" = "/etc/app" ] || fail "api-key volume is mounted at '$mnt', want /etc/app"

kc -n "$NS" rollout status deploy/app --timeout=60s >/dev/null || fail "deployment app is not rolled out"
val=$(kc -n "$NS" exec deploy/app -- cat /etc/app/api-key 2>/dev/null) || fail "cannot read /etc/app/api-key in the pod"
[ "$val" = "demo-api-key-not-real" ] || fail "/etc/app/api-key has unexpected content"
if kc -n "$NS" exec deploy/app -- printenv API_KEY >/dev/null 2>&1; then fail "API_KEY is still in the environment"; fi
pass "secret mounted as a file and RBAC limited to get api-key"
