#!/usr/bin/env bash
# Functional: two groups of two pods; deleting one worker recreates its whole group (the leader gets a
# new UID) while the other group keeps its UIDs. The group label key is from memory, not checked.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=lws-lab
GROUP_LABEL="${GROUP_LABEL:-leaderworkerset.sigs.k8s.io/group-index}"
uids() { kc -n "$NS" get pods -l "$GROUP_LABEL=$1" -o jsonpath='{range .items[*]}{.metadata.uid}{"\n"}{end}' | sort; }
ready_count() { kc -n "$NS" get pods -l "$GROUP_LABEL" --field-selector=status.phase=Running -o name | wc -l | tr -d ' '; }

wait_for 180 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get pods -l $GROUP_LABEL --field-selector=status.phase=Running -o name | wc -l) -eq 4 ]]" \
  || fail "want 4 running pods in 2 groups, have $(ready_count)"
before0="$(uids 0)"; before1="$(uids 1)"
worker="$(kc -n "$NS" get pods -l "$GROUP_LABEL=0,role=worker" -o jsonpath='{.items[0].metadata.name}')"
[[ -n "$worker" ]] || fail "no worker found in group 0"
kc -n "$NS" delete pod "$worker" --wait=false >/dev/null
wait_for 180 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get pods -l $GROUP_LABEL --field-selector=status.phase=Running -o name | wc -l) -eq 4 ]]" \
  || fail "group 0 did not come back"
sleep 5
after0="$(uids 0)"; after1="$(uids 1)"
[[ -z "$(comm -12 <(echo "$before0") <(echo "$after0"))" ]] || fail "group 0 kept a pod: the leader was not recreated"
[[ "$before1" == "$after1" ]] || fail "group 1 was disturbed"
pass "one worker failure recreated its whole group; the other group was untouched"
