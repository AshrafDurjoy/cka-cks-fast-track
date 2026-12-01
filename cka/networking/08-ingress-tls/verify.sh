#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-08

t=$(kc -n "$NS" get secret secure-tls -o jsonpath='{.type}' 2>/dev/null) || fail "secret secure-tls not found"
[[ "$t" == "kubernetes.io/tls" ]] || fail "secure-tls is type $t, want kubernetes.io/tls"
kc -n "$NS" get ingress secure >/dev/null 2>&1 || fail "ingress secure not found"

ip=$(kc -n ingress-nginx get svc ingress-nginx-controller -o jsonpath='{.spec.clusterIP}')
https() { kc -n "$NS" exec client -- curl -skv -m 5 --resolve "secure.acme.local:443:$ip" https://secure.acme.local/ 2>&1 || true; }

out=""
for _ in $(seq 1 15); do out=$(https); [[ "$out" == *secure-ok* ]] && break; sleep 2; done
[[ "$out" == *secure-ok* ]] || fail "HTTPS to secure.acme.local did not return secure-ok"
grep -q "subject: CN=secure.acme.local" <<<"$out" || fail "controller is not serving the secure-tls certificate (fake cert? check tls.hosts and secret keys)"

code=$(kc -n "$NS" exec client -- curl -s -o /dev/null -w '%{http_code}' -m 5 -H 'Host: secure.acme.local' "http://$ip/" 2>/dev/null || true)
[[ "$code" == "308" ]] || fail "plain HTTP returned $code, want 308 redirect"
pass "secure.acme.local serves its own certificate and redirects HTTP"
