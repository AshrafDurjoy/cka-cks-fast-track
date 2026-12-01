#!/usr/bin/env bash
# Reference solution: read the digest the node actually pulled and pin to it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sc-01

image_id="$(kc -n "$NS" get pod -l app=api -o jsonpath='{.items[0].status.containerStatuses[0].imageID}')"
digest="${image_id##*@}"
[[ "$digest" == sha256:* ]] || fail "could not read a digest from imageID '$image_id'"
kc -n "$NS" set image deploy/api nginx="nginx@${digest}"
kc -n "$NS" rollout status deploy/api --timeout=120s
kc -n "$NS" get deploy api -o jsonpath='{.spec.template.spec.containers[0].image}'
echo
