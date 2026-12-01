#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-04

img=$(kc -n "$NS" get deploy api -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null) || fail "deployment api missing"
[[ "$img" == "hashicorp/http-echo:1.0.0" ]] || fail "deployment api was changed, fix the Service instead"

pods=$(kc -n "$NS" get pods -l app=api -o jsonpath='{.items[*].status.podIP}' | tr ' ' '\n' | sort | xargs)
eps=$(kc -n "$NS" get endpointslices -l kubernetes.io/service-name=api \
  -o jsonpath='{range .items[*].endpoints[?(@.conditions.ready==true)]}{.addresses[0]}{"\n"}{end}' | sort | xargs)
[[ -n "$eps" ]] || fail "service api has no ready endpoints (selector)"
[[ "$eps" == "$pods" ]] || fail "endpoints ($eps) do not match api pods ($pods)"

port=$(kc -n "$NS" get endpointslices -l kubernetes.io/service-name=api -o jsonpath='{.items[0].ports[0].port}')
[[ "$port" == "5678" ]] || fail "endpoint port is $port, want 5678 (targetPort)"

out=$(kc -n "$NS" exec client -- curl -s -m 5 http://api 2>&1 || true)
[[ "$out" == *api-ok* ]] || fail "curl http://api did not return api-ok"
pass "service api has endpoints $eps on 5678 and answers"
