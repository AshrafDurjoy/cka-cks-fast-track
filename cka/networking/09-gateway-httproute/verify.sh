#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-09
GW=http://nginx-gateway.nginx-gateway.svc.cluster.local

cls=$(kc -n "$NS" get gateway web-gw -o jsonpath='{.spec.gatewayClassName}' 2>/dev/null) || fail "gateway web-gw not found"
[[ "$cls" == "nginx" ]] || fail "web-gw uses class $cls, want nginx"
prog=$(kc -n "$NS" get gateway web-gw -o jsonpath='{.status.conditions[?(@.type=="Programmed")].status}')
[[ "$prog" == "True" ]] || fail "gateway web-gw is not Programmed"

kc -n "$NS" get httproute web-route >/dev/null 2>&1 || fail "httproute web-route not found"
acc=$(kc -n "$NS" get httproute web-route -o jsonpath='{.status.parents[0].conditions[?(@.type=="Accepted")].status}')
res=$(kc -n "$NS" get httproute web-route -o jsonpath='{.status.parents[0].conditions[?(@.type=="ResolvedRefs")].status}')
[[ "$acc" == "True" ]] || fail "web-route not Accepted by web-gw (hostname or allowedRoutes)"
[[ "$res" == "True" ]] || fail "web-route backendRefs not resolved"

get() { kc -n "$NS" exec client -- curl -s -m 5 -H 'Host: gw.acme.local' -w ' %{http_code}' "$GW$1" 2>/dev/null || true; }
for _ in $(seq 1 15); do [[ "$(get /alpha)" == *alpha-ok* ]] && break; sleep 2; done
[[ "$(get /alpha)" == *alpha-ok* ]] || fail "/alpha did not reach alpha"
[[ "$(get /beta/x)" == *beta-ok* ]] || fail "/beta/x did not reach beta"
[[ "$(get /)" == *" 404" ]] || fail "/ should return 404"
pass "web-gw routes /alpha and /beta"
