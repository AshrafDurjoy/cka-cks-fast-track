#!/usr/bin/env bash
# Status: not run
# Removes the acme.internal block from cluster CoreDNS and deletes the namespace.
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"

core=$(kc -n kube-system get cm coredns -o jsonpath='{.data.Corefile}')
if grep -q 'cka-net-11 begin' <<<"$core"; then
  new=$(sed '/# cka-net-11 begin/,/# cka-net-11 end/d' <<<"$core")
  kc -n kube-system create configmap coredns --from-literal=Corefile="$new" \
    --dry-run=client -o yaml | kc replace -f -
  kc -n kube-system rollout restart deployment coredns
  kc -n kube-system rollout status deployment coredns --timeout=120s
elif grep -q 'acme.internal' <<<"$core"; then
  echo "acme.internal block found without markers. Remove it with: kubectl -n kube-system edit cm coredns" >&2
fi
kc delete ns cka-net-11 --ignore-not-found
