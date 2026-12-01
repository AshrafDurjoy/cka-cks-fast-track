#!/usr/bin/env bash
# Integration test: the driver publishes ResourceSlices, the scheduler allocates from them, and a claim
# goes from pending to allocated within a time threshold (performance check). Status: not run.
set -euo pipefail
MAX_SECONDS="${MAX_SECONDS:-30}"   # claim to Running; a starting guess, not measured
k() { kubectl --context "${KUBE_CONTEXT:-kind-cka}" "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"

[[ "$(k get resourceslices --no-headers 2>/dev/null | wc -l | tr -d ' ')" -gt 0 ]] || fail "no ResourceSlices: is the driver running?"
k apply -f "$HERE/whole-gpu.yaml" >/dev/null
t0=$(date +%s)
k -n gpu-dra-01 wait --for=condition=Ready pod/trainer --timeout=120s >/dev/null || fail "trainer never Ready"
took=$(( $(date +%s) - t0 ))
echo "claim to Running took ${took}s (threshold ${MAX_SECONDS}s)"
[[ "$took" -le "$MAX_SECONDS" ]] || fail "slower than threshold"
echo "PASS: slices published, claim allocated, pod running"
