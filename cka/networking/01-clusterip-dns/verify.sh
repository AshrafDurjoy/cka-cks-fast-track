#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-01

type=$(kc -n "$NS" get svc web -o jsonpath='{.spec.type}' 2>/dev/null) || fail "service web not found"
[[ "$type" == "ClusterIP" ]] || fail "service web is type $type, want ClusterIP"
ip=$(kc -n "$NS" get svc web -o jsonpath='{.spec.clusterIP}')

eps=$(kc -n "$NS" get endpointslices -l kubernetes.io/service-name=web \
  -o jsonpath='{.items[*].endpoints[?(@.conditions.ready==true)].addresses[0]}')
[[ -n "$eps" ]] || fail "service web has no ready endpoints (check selector and targetPort)"

dns=$(kc -n "$NS" exec client -- nslookup web.cka-net-01.svc.cluster.local 2>&1 || true)
grep -q "$ip" <<<"$dns" || fail "web.cka-net-01.svc.cluster.local did not resolve to $ip"

body=$(kc -n "$NS" exec client -- wget -qO- -T 5 http://web 2>&1 || true)
grep -q "Welcome to nginx" <<<"$body" || fail "http://web did not return the nginx page"

pass "web resolves to $ip and serves HTTP"
