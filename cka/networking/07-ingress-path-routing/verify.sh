#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-07
CTRL=http://ingress-nginx-controller.ingress-nginx.svc.cluster.local

kc -n "$NS" get ingress shop >/dev/null 2>&1 || fail "ingress shop not found"
cls=$(kc -n "$NS" get ingress shop -o jsonpath='{.spec.ingressClassName}')
[[ "$cls" == "nginx" ]] || fail "ingressClassName is '$cls', want nginx"

get() { kc -n "$NS" exec client -- curl -s -m 5 -H 'Host: shop.acme.local' -w ' %{http_code}' "$CTRL$1" 2>/dev/null || true; }

# The controller needs a few seconds to load a new Ingress.
for _ in $(seq 1 15); do [[ "$(get /alpha)" == *alpha-ok* ]] && break; sleep 2; done
[[ "$(get /alpha)" == *alpha-ok* ]] || fail "/alpha did not reach alpha"
[[ "$(get /alpha/deep)" == *alpha-ok* ]] || fail "/alpha/deep did not reach alpha (pathType Prefix?)"
[[ "$(get /beta)" == *beta-ok* ]] || fail "/beta did not reach beta"
[[ "$(get /)" == *" 404" ]] || fail "/ should return 404 from the default backend"
pass "shop.acme.local routes /alpha and /beta"
