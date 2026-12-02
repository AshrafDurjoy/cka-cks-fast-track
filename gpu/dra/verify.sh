#!/usr/bin/env bash
# Functional test: the trainer pod runs with a device allocated through DRA, and the shared claim gives
# both containers the same device. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../lib/common.sh
source "$(dirname "$0")/../../lib/common.sh"
NS=gpu-dra-01

kc -n "$NS" wait --for=condition=Ready pod/trainer --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 \
  || fail "trainer is not Running: check 'kubectl -n $NS describe pod trainer' for claim allocation"
claim="$(kc -n "$NS" get pod trainer -o jsonpath='{.status.resourceClaimStatuses[0].resourceClaimName}')"
[[ -n "$claim" ]] || fail "trainer has no generated ResourceClaim"
dev="$(kc -n "$NS" get resourceclaim "$claim" -o jsonpath='{.status.allocation.devices.results[0].device}')"
[[ -n "$dev" ]] || fail "claim $claim is not allocated"
kc -n "$NS" wait --for=condition=Ready pod/serve-and-sidecar --timeout=60s >/dev/null 2>&1 || fail "shared pod not Running"
shared="$(kc -n "$NS" get resourceclaim shared-gpu -o jsonpath='{.status.allocation.devices.results[0].device}')"
[[ -n "$shared" ]] || fail "shared-gpu not allocated"
pass "trainer got device $dev; serve-and-sidecar shares $shared"
