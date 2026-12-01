#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-11

core=$(kc -n kube-system get cm coredns -o jsonpath='{.data.Corefile}')
grep -Eq '^[[:space:]]*acme\.internal(:53)?[[:space:]]*\{' <<<"$core" || fail "no acme.internal server block in the coredns Corefile"
grep -A6 'acme.internal' <<<"$core" | grep -q 'forward' || fail "acme.internal block has no forward line"

out=""
for _ in $(seq 1 30); do
  out=$(kc -n "$NS" exec dnsutils -- nslookup db.acme.internal 2>&1 || true)
  [[ "$out" == *10.20.30.40* ]] && break
  sleep 3
done
[[ "$out" == *10.20.30.40* ]] || fail "db.acme.internal does not resolve to 10.20.30.40"

k=$(kc -n "$NS" exec dnsutils -- nslookup kubernetes.default.svc.cluster.local 2>&1 || true)
kip=$(kc -n default get svc kubernetes -o jsonpath='{.spec.clusterIP}')
[[ "$k" == *"$kip"* ]] || fail "cluster DNS broken: kubernetes.default.svc.cluster.local does not resolve"
pass "db.acme.internal resolves via the stub block and cluster DNS still works"
