#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-05
URL=http://web.cka-net-05.svc.cluster.local

reach() { kc -n "$1" exec "$2" -- curl -s -o /dev/null -w '%{http_code}' -m 3 "$URL" 2>/dev/null || true; }

deny=$(kc -n "$NS" get netpol -o jsonpath='{range .items[*]}{.metadata.name}={.spec.podSelector}{"\n"}{end}' 2>/dev/null || true)
grep -Eq '=(\{\}|map\[\])?$' <<<"$deny" || fail "no NetworkPolicy with an empty podSelector (default deny) in $NS"

[[ "$(reach "$NS-frontend" client)" == "200" ]] || fail "frontend namespace cannot reach web (label or allow rule)"
[[ "$(reach "$NS-other" client)" != "200" ]] || fail "other namespace can still reach web (missing deny, or CNI does not enforce NetworkPolicy)"
[[ "$(reach "$NS" insider)" != "200" ]] || fail "insider pod in $NS can still reach web (default deny missing)"
pass "only team=frontend namespaces reach web"
