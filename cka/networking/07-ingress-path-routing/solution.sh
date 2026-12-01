#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-07

create() {
  kc -n "$NS" create ingress shop --class=nginx \
    --rule="shop.acme.local/alpha*=alpha:80" \
    --rule="shop.acme.local/beta*=beta:80" \
    --dry-run=client -o yaml | kc apply -f -
}
# Retry while the ingress-nginx admission webhook warms up.
# shellcheck disable=SC2317 # called indirectly by wait_for
wait_for 90 create || fail "could not create ingress shop"
kc -n "$NS" get ingress shop
