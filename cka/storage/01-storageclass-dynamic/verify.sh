#!/usr/bin/env bash
# PASS when StorageClass fast is set up as asked and a PVC on it is Bound and mounted. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-01

kc get storageclass fast >/dev/null 2>&1 || fail "storageclass fast not found"
sc() { kc get storageclass fast -o jsonpath="{.$1}"; }
default_prov="$(kc get storageclass -o jsonpath='{range .items[?(@.metadata.annotations.storageclass\.kubernetes\.io/is-default-class=="true")]}{.provisioner}{end}')"
[[ "$(sc provisioner)" == "$default_prov" ]] || fail "fast must use the cluster's provisioner ($default_prov)"
[[ "$(sc reclaimPolicy)" == "Retain" ]] || fail "reclaimPolicy must be Retain"
[[ "$(sc volumeBindingMode)" == "WaitForFirstConsumer" ]] || fail "volumeBindingMode must be WaitForFirstConsumer"
[[ "$(sc 'metadata.annotations.storageclass\.kubernetes\.io/is-default-class')" != "true" ]] || fail "fast must not become the default class"
kc -n "$NS" wait --for=condition=Ready pod/writer --timeout="${VERIFY_TIMEOUT:-90}s" >/dev/null 2>&1 || fail "pod writer is not Ready"
[[ "$(kc -n "$NS" get pvc data -o jsonpath='{.spec.storageClassName}')" == "fast" ]] || fail "pvc data must use class fast"
[[ "$(kc -n "$NS" get pvc data -o jsonpath='{.status.phase}')" == "Bound" ]] || fail "pvc data is not Bound"
out="$(kc -n "$NS" exec writer -- cat /data/hello 2>/dev/null || true)"
[[ "$out" == "hello" ]] || fail "/data/hello in writer does not contain hello"
pass "class fast provisions a Retain volume that writer uses"
