#!/usr/bin/env bash
# Functional on kind: (1) with the queue at 2 CPU the TrainJob is held as a whole (Workload not
# admitted, no trainer pods running); (2) after raising the queue to 3 CPU and 7Gi it runs to completion.
# TrainJob condition names and the Workload label are from memory, not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=trainer-lab
CTX="${KUBE_CONTEXT:-kind-cka}"
kc apply -f "$HERE/trainjob.yaml" >/dev/null
sleep 20
running="$(kc -n "$NS" get pods --field-selector=status.phase=Running -o name | wc -l | tr -d ' ')"
[[ "$running" == 0 ]] || fail "pods started with too little quota: $running running (half-started job)"
admitted="$(kc -n "$NS" get workloads -o jsonpath='{.items[0].status.conditions[?(@.type=="Admitted")].status}' 2>/dev/null || true)"
[[ "$admitted" != True ]] || fail "Workload admitted although the whole job does not fit"
echo "held as a whole: no pods, Workload not admitted"

kc patch clusterqueue trainer-cq --type json -p '[
  {"op":"replace","path":"/spec/resourceGroups/0/flavors/0/resources/0/nominalQuota","value":3},
  {"op":"replace","path":"/spec/resourceGroups/0/flavors/0/resources/1/nominalQuota","value":"7Gi"}]' >/dev/null
kc -n "$NS" patch resourcequota lab --type merge -p '{"spec":{"hard":{"requests.cpu":"3","requests.memory":"7Gi"}}}' >/dev/null
wait_for 900 bash -c "kubectl --context $CTX -n $NS get trainjob ddp-cpu -o jsonpath='{.status.conditions[?(@.type==\"Complete\")].status}' | grep -qx True" \
  || fail "TrainJob did not complete after the quota was raised"
pass "held while it did not fit, completed once it did"
