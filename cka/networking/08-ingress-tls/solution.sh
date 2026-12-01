#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-08
WORK="$(cd "$(dirname "$0")" && pwd)/.work"

kc -n "$NS" create secret tls secure-tls --cert="$WORK/tls.crt" --key="$WORK/tls.key" \
  --dry-run=client -o yaml | kc apply -f -
create() {
  kc -n "$NS" create ingress secure --class=nginx \
    --rule="secure.acme.local/*=secure:80,tls=secure-tls" \
    --dry-run=client -o yaml | kc apply -f -
}
wait_for 90 create || fail "could not create ingress secure"
