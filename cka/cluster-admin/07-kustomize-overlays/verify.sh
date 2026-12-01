#!/usr/bin/env bash
# PASS when the prod overlay renders and is applied: prod- prefix, 3 replicas, env=prod, memory request 128Mi. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-07
OVERLAY="$HERE/work/overlays/prod"

[[ -f "$OVERLAY/kustomization.yaml" ]] || fail "write the overlay at work/overlays/prod/kustomization.yaml"
kc kustomize "$OVERLAY" >/dev/null 2>&1 || fail "kubectl kustomize work/overlays/prod does not render"
kc -n "$NS" get deploy prod-web >/dev/null 2>&1 || fail "deployment prod-web not found in $NS (apply with kubectl apply -k)"
[[ "$(kc -n "$NS" get deploy prod-web -o jsonpath='{.spec.replicas}')" == "3" ]] || fail "prod-web must have 3 replicas"
[[ "$(kc -n "$NS" get deploy prod-web -o jsonpath='{.metadata.labels.env}')" == "prod" ]] || fail "prod-web must carry label env=prod"
[[ "$(kc -n "$NS" get deploy prod-web -o jsonpath='{.spec.template.spec.containers[0].resources.requests.memory}')" == "128Mi" ]] \
  || fail "prod overlay must patch the memory request to 128Mi"
kc -n "$NS" get svc prod-web >/dev/null 2>&1 || fail "service prod-web not found"
kc -n "$NS" get deploy web >/dev/null 2>&1 && fail "base 'web' was applied too; apply only the overlay"
kc -n "$NS" rollout status deploy/prod-web --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "prod-web not rolled out"
pass "prod overlay applied: prod-web, 3 replicas, env=prod, 128Mi"
