#!/usr/bin/env bash
set -uo pipefail
CLUSTER="${CLUSTER:-cka}"
fail=0
check() { if "${@:2}" >/dev/null 2>&1; then echo "PASS  $1"; else echo "FAIL  $1"; fail=1; fi; }
check "docker reachable" docker info
check "kind cluster exists" bash -c "kind get clusters | grep -qx $CLUSTER"
check "3 nodes Ready" bash -c "[ \$(kubectl --context kind-$CLUSTER get nodes --no-headers | grep -c ' Ready') -eq 3 ]"
check "can run a pod" kubectl --context "kind-$CLUSTER" run verify-$$ --image=busybox:1.36.1 --restart=Never --rm -i -- true
exit $fail
