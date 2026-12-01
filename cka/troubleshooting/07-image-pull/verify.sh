#!/usr/bin/env bash
# PASS when the shop rollout completes on a pinned, existing nginx tag. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-07

kc -n "$NS" get deploy shop >/dev/null 2>&1 || fail "deployment shop not found in $NS"
kc -n "$NS" rollout status deploy/shop --timeout="${VERIFY_TIMEOUT:-90}s" >/dev/null 2>&1 \
  || fail "shop rollout is not complete (check ErrImagePull in describe pod)"
img="$(kc -n "$NS" get deploy shop -o jsonpath='{.spec.template.spec.containers[0].image}')"
[[ "$img" == nginx:1.27.* ]] || fail "shop image is $img, want a pinned nginx:1.27.x tag"
ready="$(kc -n "$NS" get deploy shop -o jsonpath='{.status.readyReplicas}')"
[[ "${ready:-0}" == "3" ]] || fail "shop has ${ready:-0} ready replicas, want 3"
pass "shop runs $img with 3 ready replicas"
