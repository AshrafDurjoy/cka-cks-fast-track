#!/usr/bin/env bash
# PASS when PVC data is Bound and pod app is Ready. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-14

kc -n "$NS" get pvc data >/dev/null 2>&1 || fail "pvc data not found in $NS"
kc -n "$NS" wait --for=condition=Ready pod/app --timeout="${VERIFY_TIMEOUT:-90}s" >/dev/null 2>&1 \
  || fail "pod app is not Ready"
phase="$(kc -n "$NS" get pvc data -o jsonpath='{.status.phase}')"
[[ "$phase" == "Bound" ]] || fail "pvc data is $phase, want Bound"
sc="$(kc -n "$NS" get pvc data -o jsonpath='{.spec.storageClassName}')"
kc get storageclass "$sc" >/dev/null 2>&1 || fail "pvc uses storage class $sc, which does not exist"
pass "pvc data is Bound on class $sc and pod app is Ready"
