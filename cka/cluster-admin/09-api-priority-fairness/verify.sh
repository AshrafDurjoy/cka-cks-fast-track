#!/usr/bin/env bash
# PASS when FlowSchema noisy routes the noisy SA to a limited, queuing, small priority level ahead of the
# built-in schemas, the API server classifies a request as that SA into noisy-low, and /readyz answers in
# under 2 s. The X-Kubernetes-PF-PriorityLevel-UID response header and impersonation being classified as
# the impersonated user are from memory, not checked. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-09
SA="system:serviceaccount:$NS:noisy"

kc get prioritylevelconfiguration noisy-low >/dev/null 2>&1 || fail "PriorityLevelConfiguration noisy-low not found"
[[ "$(kc get plc noisy-low -o jsonpath='{.spec.type}')" == Limited ]] || fail "noisy-low must be type Limited"
shares="$(kc get plc noisy-low -o jsonpath='{.spec.limited.nominalConcurrencyShares}')"
[[ -n "$shares" && "$shares" -le 5 ]] || fail "nominalConcurrencyShares must be 5 or less (got '$shares')"
[[ "$(kc get plc noisy-low -o jsonpath='{.spec.limited.limitResponse.type}')" == Queue ]] || fail "excess must queue, not reject"

kc get flowschema noisy >/dev/null 2>&1 || fail "FlowSchema noisy not found"
[[ "$(kc get flowschema noisy -o jsonpath='{.spec.priorityLevelConfiguration.name}')" == noisy-low ]] || fail "FlowSchema noisy must point at noisy-low"
prec="$(kc get flowschema noisy -o jsonpath='{.spec.matchingPrecedence}')"
[[ "$prec" -lt 9000 ]] || fail "matchingPrecedence $prec is too high: a built-in schema matches first"
[[ "$(kc get flowschema noisy -o jsonpath='{.spec.distinguisherMethod.type}')" == ByUser ]] || fail "use distinguisherMethod ByUser"

want="$(kc get plc noisy-low -o jsonpath='{.metadata.uid}')"
got="$(kc -n "$NS" get pods --as "$SA" -v=8 2>&1 | grep -i 'X-Kubernetes-Pf-Prioritylevel-Uid' | head -1 | awk '{print $NF}')"
[[ "$got" == "$want" ]] || fail "a request as $SA was classified to '$got', not noisy-low ($want)"

start=$SECONDS
kc get --raw /readyz >/dev/null || fail "/readyz failed"
(( SECONDS - start < 2 )) || fail "/readyz took $((SECONDS - start)) s while noisy runs"
pass "noisy SA is isolated in noisy-low; system traffic unaffected"
