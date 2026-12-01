#!/usr/bin/env bash
# PASS when: default deny for ingress and egress exists, frontend reaches web, nothing else does.
# Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
NS=cks-cs-01

can_get() { kc -n "$NS" exec "$1" -- wget -qO- -T 3 "http://$2" >/dev/null 2>&1; }

kc get ns "$NS" >/dev/null 2>&1 || fail "namespace $NS missing, run setup.sh"

found=""
for np in $(kc -n "$NS" get networkpolicy -o jsonpath='{.items[*].metadata.name}'); do
  sel=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.podSelector}')
  types=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.policyTypes[*]}')
  ing=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.ingress}')
  eg=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.egress}')
  if [[ "$sel" == "{}" && "$types" == *Ingress* && "$types" == *Egress* && -z "$ing" && -z "$eg" ]]; then
    found=$np
  fi
done
[[ -n "$found" ]] || fail "no default deny policy (podSelector {}, policyTypes Ingress and Egress, no rules)"

can_get frontend web || fail "frontend cannot reach web (check DNS egress and the allow rules)"
can_get intruder web && fail "intruder can reach web, ingress to web must allow only role=frontend"
can_get frontend api && fail "frontend can reach api, only web should be allowed"
pass "default deny $found in place, only frontend -> web:80 allowed"
