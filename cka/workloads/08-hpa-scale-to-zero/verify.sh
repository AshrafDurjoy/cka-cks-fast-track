#!/usr/bin/env bash
# PASS when the worker HPA can hold the Deployment at zero on an external queue metric and reports
# ScaledToZero. Facts checked against the v1.37 release blog (opened 2026-12-01): HPA scale to zero is
# Beta and on by default in v1.37, set with spec.minReplicas: 0, works only with Object or External
# metrics, and records condition ScaledToZero=True. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-08

min="$(kc -n "$NS" get hpa worker -o jsonpath='{.spec.minReplicas}')"
[[ "$min" == "0" ]] || fail "spec.minReplicas is '$min', want 0"
mtype="$(kc -n "$NS" get hpa worker -o jsonpath='{.spec.metrics[0].type}')"
[[ "$mtype" == "External" || "$mtype" == "Object" ]] || fail "metric type is '$mtype'; scale to zero needs External or Object"
for _ in $(seq "${VERIFY_TIMEOUT:-60}"); do
  z="$(kc -n "$NS" get hpa worker -o jsonpath='{.status.conditions[?(@.type=="ScaledToZero")].status}')"
  r="$(kc -n "$NS" get deploy worker -o jsonpath='{.spec.replicas}')"
  [[ "$z" == "True" && "$r" == "0" ]] && break
  sleep 1
done
[[ "${z:-}" == "True" ]] || fail "HPA has no ScaledToZero=True condition (queue empty? adapter serving queue_depth?)"
[[ "${r:-}" == "0" ]] || fail "worker has $r replicas, want 0 while the queue is empty"
pass "worker held at 0 replicas by the HPA (ScaledToZero=True) while the queue is empty"
