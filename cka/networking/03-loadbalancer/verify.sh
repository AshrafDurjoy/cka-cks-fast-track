#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-03

type=$(kc -n "$NS" get svc shop-lb -o jsonpath='{.spec.type}' 2>/dev/null) || fail "service shop-lb not found"
[[ "$type" == "LoadBalancer" ]] || fail "shop-lb is $type, want LoadBalancer"

lbip() { kc -n "$NS" get svc shop-lb -o jsonpath='{.status.loadBalancer.ingress[0].ip}'; }
# shellcheck disable=SC2317 # called indirectly by wait_for
has_ip() { [[ -n "$(lbip)" ]]; }
wait_for 60 has_ip || fail "shop-lb has no EXTERNAL-IP (is MetalLB running with a pool?)"
ip=$(lbip)

out=$(kc -n "$NS" exec client -- curl -s -m 5 "http://$ip" 2>&1 || true)
[[ "$out" == *lb-ok* ]] || fail "http://$ip did not return lb-ok"
pass "shop-lb serves lb-ok on $ip"
