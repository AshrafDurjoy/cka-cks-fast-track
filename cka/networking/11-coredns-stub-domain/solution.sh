#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-11

ip=$(kc -n "$NS" get svc acme-dns -o jsonpath='{.spec.clusterIP}')
core=$(kc -n kube-system get cm coredns -o jsonpath='{.data.Corefile}')
if ! grep -q 'cka-net-11 begin' <<<"$core"; then
  new="${core}
# cka-net-11 begin
acme.internal:53 {
    errors
    cache 30
    forward . ${ip}
}
# cka-net-11 end
"
  kc -n kube-system create configmap coredns --from-literal=Corefile="$new" \
    --dry-run=client -o yaml | kc replace -f -
fi
kc -n kube-system rollout restart deployment coredns
kc -n kube-system rollout status deployment coredns --timeout=120s
