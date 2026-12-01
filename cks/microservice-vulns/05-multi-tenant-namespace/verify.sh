#!/usr/bin/env bash
# Test for scenario 05. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-05
OTHER=cks-mv-05-other

require_tool jq
[ "$(kc -n "$NS" get resourcequota tenant-quota -o jsonpath='{.spec.hard.pods}' 2>/dev/null)" = "10" ] || fail "ResourceQuota tenant-quota with pods=10 not found"
[ -n "$(kc -n "$NS" get resourcequota tenant-quota -o jsonpath='{.spec.hard.requests\.cpu}')" ] || fail "tenant-quota does not cap requests.cpu"

lim=$(kc -n "$NS" run lr-probe --image="$BUSYBOX_IMAGE" --dry-run=server -o jsonpath='{.spec.containers[0].resources.limits.cpu}' -- sleep 1 2>/dev/null || true)
[ "$lim" = "250m" ] || fail "LimitRange did not inject default cpu limit 250m (got '$lim')"

deny=$(kc -n "$NS" get networkpolicy -o json | jq -r '.items[] | select((.spec.podSelector | length) == 0) | select(.spec.policyTypes | index("Ingress") and index("Egress")) | select((.spec.ingress // []) == [] and (.spec.egress // []) == []) | .metadata.name')
[ -n "$deny" ] || fail "no default deny policy (podSelector {}, Ingress+Egress, no rules)"

kc -n "$OTHER" exec intruder -- wget -qO- -T 3 "http://web.$NS:8080" >/dev/null 2>&1 && fail "intruder in $OTHER can still reach web"
out=$(kc -n "$NS" exec tenant-client -- wget -qO- -T 5 http://web:8080 2>/dev/null || true)
[ "$out" = "team-a-ok" ] || fail "tenant-client cannot reach web by service name (check same-namespace and DNS egress)"

can() { kc -n "$1" auth can-i "$2" "$3" --as=alice --as-group=team-a 2>/dev/null || true; }
[ "$(can "$NS" create deployments.apps)" = "yes" ] || fail "team-a cannot create deployments in $NS"
[ "$(can "$NS" delete networkpolicies.networking.k8s.io)" = "no" ] || fail "team-a can delete networkpolicies"
[ "$(can "$NS" update resourcequotas)" = "no" ] || fail "team-a can change resourcequotas"
[ "$(can "$NS" delete limitranges)" = "no" ] || fail "team-a can delete limitranges"
[ "$(can default create deployments.apps)" = "no" ] || fail "team-a can create deployments outside $NS"
pass "tenant namespace isolated"
