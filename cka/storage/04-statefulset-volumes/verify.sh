#!/usr/bin/env bash
# PASS when StatefulSet db runs 2 replicas, each with its own Bound PVC from volumeClaimTemplates. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-04

kc -n "$NS" get statefulset db >/dev/null 2>&1 || fail "statefulset db not found in $NS"
[[ "$(kc -n "$NS" get statefulset db -o jsonpath='{.spec.serviceName}')" == "db" ]] || fail "serviceName must be db"
[[ "$(kc -n "$NS" get svc db -o jsonpath='{.spec.clusterIP}' 2>/dev/null)" == "None" ]] || fail "service db must be headless (clusterIP: None)"
kc -n "$NS" rollout status statefulset/db --timeout="${VERIFY_TIMEOUT:-120}s" >/dev/null 2>&1 || fail "db is not fully Ready"
[[ "$(kc -n "$NS" get statefulset db -o jsonpath='{.status.readyReplicas}')" == "2" ]] || fail "db must have 2 ready replicas"
for i in 0 1; do
  [[ "$(kc -n "$NS" get pvc "data-db-$i" -o jsonpath='{.status.phase}' 2>/dev/null)" == "Bound" ]] || fail "pvc data-db-$i is not Bound"
  out="$(kc -n "$NS" exec "db-$i" -- cat /data/id 2>/dev/null || true)"
  [[ "$out" == "db-$i" ]] || fail "db-$i should have written its own name to /data/id"
done
pass "db-0 and db-1 each own a Bound volume"
