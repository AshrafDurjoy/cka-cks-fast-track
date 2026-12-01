#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-06

types=$(kc -n "$NS" get netpol client-egress -o jsonpath='{.spec.policyTypes}' 2>/dev/null) || fail "netpol client-egress not found"
[[ "$types" == *Egress* ]] || fail "client-egress does not govern Egress"

out=$(kc -n "$NS" exec client -- curl -s -m 5 http://api 2>&1 || true)
[[ "$out" == *api-ok* ]] || fail "client cannot reach http://api (DNS rule or api rule wrong)"

# shellcheck disable=SC2016 # $? must expand inside the pod
rc=$(kc -n "$NS" exec client -- sh -c 'curl -s -o /dev/null -m 3 http://other; echo $?' 2>/dev/null | tail -1 || true)
[[ "$rc" == "0" ]] && fail "client can still reach http://other (policy not enforced?)"
[[ "$rc" == "6" ]] && fail "other did not resolve: DNS is blocked, allow UDP/TCP 53 to kube-dns"
[[ "$rc" == "28" ]] || fail "unexpected curl exit code $rc for http://other, want 28 (timeout)"
pass "client reaches api, DNS works, other is blocked"
