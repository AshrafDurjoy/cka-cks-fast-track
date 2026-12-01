#!/usr/bin/env bash
# Functional on kind: the warm pool holds room; when the server scales out, placeholder pods are
# preempted (they have the lowest priority) and the server replicas start without waiting for a node.
# Uses kubectl scale to stand in for the cron window. Needs demo.yaml applied (tests/e2e.sh). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=predictive-lab
running() { kc -n "$NS" get pods -l "app=$1" --field-selector=status.phase=Running -o name | wc -l | tr -d ' '; }

wait_for 120 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get pods -l app=warm-pool --field-selector=status.phase=Running -o name | wc -l) -eq 2 ]]" \
  || fail "warm pool not running"
# Fill the cluster so the extra server replicas only fit by preempting placeholders: scale until Pending.
kc -n "$NS" scale deploy/server --replicas=6 >/dev/null
start=$SECONDS
wait_for 180 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get pods -l app=server --field-selector=status.phase=Running -o name | wc -l) -ge 6 ]]" \
  || fail "server did not reach 6 running replicas (cluster too small? see README)"
echo "server at 6 replicas in $((SECONDS - start)) s; warm-pool running: $(running warm-pool)"
if kc -n "$NS" get events --field-selector reason=Preempted -o name | grep -q .; then
  echo "placeholders were preempted to make room"
else
  echo "note: no preemption needed (the cluster had spare room); shrink node capacity to see it"
fi
kc -n "$NS" scale deploy/server --replicas=1 >/dev/null
pass "scale-out completed with the warm pool in place"
