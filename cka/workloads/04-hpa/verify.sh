#!/usr/bin/env bash
# PASS when an autoscaling/v2 HPA targets deploy/cpu-app at 50% CPU, 1 to 5 replicas. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-04

kc -n "$NS" get hpa cpu-app >/dev/null 2>&1 || fail "hpa cpu-app not found in $NS"
jp() { kc -n "$NS" get hpa cpu-app -o jsonpath="{.spec.$1}"; }
[[ "$(jp scaleTargetRef.kind)/$(jp scaleTargetRef.name)" == "Deployment/cpu-app" ]] || fail "hpa must target Deployment cpu-app"
[[ "$(jp minReplicas)" == "1" ]] || fail "minReplicas must be 1"
[[ "$(jp maxReplicas)" == "5" ]] || fail "maxReplicas must be 5"
[[ "$(jp 'metrics[0].resource.name')" == "cpu" ]] || fail "metric must be resource cpu"
[[ "$(jp 'metrics[0].resource.target.averageUtilization')" == "50" ]] || fail "target must be 50% average utilization"
req="$(kc -n "$NS" get deploy cpu-app -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}')"
[[ -n "$req" ]] || fail "cpu-app has no CPU request, so utilization cannot be computed"
active="$(kc -n "$NS" get hpa cpu-app -o jsonpath='{.status.conditions[?(@.type=="ScalingActive")].status}')"
if [[ "$active" != "True" ]]; then
  echo "note: ScalingActive is '${active:-unknown}'. Install metrics-server to see real scaling (README)."
fi
pass "hpa cpu-app is configured correctly"
