#!/usr/bin/env bash
# PASS when every container in deploy/api uses an image pinned by sha256 digest. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sc-01

images="$(kc -n "$NS" get deploy api -o jsonpath='{range .spec.template.spec.containers[*]}{.image}{"\n"}{end}')"
[[ -n "$images" ]] || fail "deployment api not found in $NS"
while read -r img; do
  [[ "$img" =~ @sha256:[0-9a-f]{64}$ ]] || fail "image $img is not pinned by digest"
done <<<"$images"
kc -n "$NS" rollout status deploy/api --timeout="${VERIFY_TIMEOUT:-90}s" >/dev/null 2>&1 || fail "api did not roll out with the pinned image"
running="$(kc -n "$NS" get pod -l app=api -o jsonpath='{.items[0].status.containerStatuses[0].imageID}')"
pass "api pinned by digest; running imageID $running"
