#!/usr/bin/env bash
# Functional: both rank pods have net1 on the fabric subnet and reach each other over it.
# Needs kind with Multus (tests/e2e.sh sets it up). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=gpu-networking

for p in rank-0 rank-1; do
  kc -n "$NS" exec "$p" -- ip -4 addr show net1 2>/dev/null | grep -q "10.200.0." || fail "$p has no net1 on 10.200.0.0/24"
done
IP1="$(kc -n "$NS" exec rank-1 -- ip -4 -o addr show net1 | awk '{print $4}' | cut -d/ -f1)"
kc -n "$NS" exec rank-0 -- ping -c 2 -W 2 -I net1 "$IP1" >/dev/null || fail "rank-0 cannot reach rank-1 ($IP1) over net1"
pass "two ranks talk over the secondary network ($IP1)"
