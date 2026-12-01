#!/usr/bin/env bash
# Reference fix: recreate the PVC on the default StorageClass, then the pod. Status: not run.
# storageClassName cannot be changed on an existing PVC.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-14

default_sc="$(kc get storageclass -o jsonpath='{range .items[?(@.metadata.annotations.storageclass\.kubernetes\.io/is-default-class=="true")]}{.metadata.name}{end}')"
[[ -n "$default_sc" ]] || default_sc="$(kc get storageclass -o jsonpath='{.items[0].metadata.name}')"
echo "Using StorageClass $default_sc"

kc -n "$NS" delete pod app --wait=true
kc -n "$NS" delete pvc data --wait=true
sed "s/storageClassName: fast-ssd/storageClassName: ${default_sc}/" "$(dirname "$0")/app.yaml" | kc -n "$NS" apply -f -
kc -n "$NS" wait --for=condition=Ready pod/app --timeout=120s
kc -n "$NS" get pvc data
