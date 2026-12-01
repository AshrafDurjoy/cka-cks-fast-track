#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-10

rules=$(kc -n "$NS" get httproute app -o jsonpath='{.spec.rules[*].backendRefs[*].name}' 2>/dev/null) || fail "httproute app not found"
w=$(kc -n "$NS" get httproute app -o jsonpath='{range .spec.rules[0].backendRefs[*]}{.name}={.weight}{" "}{end}')
[[ "$w" == *"app-v1=80 "* && "$w" == *"app-v2=20 "* ]] || fail "weights are '$w' (backends: $rules), want app-v1=80 app-v2=20"
acc=$(kc -n "$NS" get httproute app -o jsonpath='{.status.parents[0].conditions[?(@.type=="Accepted")].status}')
[[ "$acc" == "True" ]] || fail "route app is not Accepted"

sleep 3
# shellcheck disable=SC2016 # expands inside the pod
out=$(kc -n "$NS" exec client -- sh -c 'for i in $(seq 1 100); do curl -s -m 3 -H "Host: canary.acme.local" http://nginx-gateway.nginx-gateway.svc.cluster.local/; echo; done' 2>/dev/null || true)
v1=$(grep -cx v1 <<<"$out" || true)
v2=$(grep -cx v2 <<<"$out" || true)
((v1 + v2 >= 95)) || fail "only $((v1 + v2)) of 100 requests answered"
((v2 >= 8 && v2 <= 35)) || fail "v2 got $v2 of 100 requests, want about 20 (8 to 35)"
pass "split v1=$v1 v2=$v2"
