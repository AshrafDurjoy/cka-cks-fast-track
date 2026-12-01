#!/usr/bin/env bash
# Test for scenario 01. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-01

enforce=$(kc get ns "$NS" -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}')
[ "$enforce" = "restricted" ] || fail "namespace enforce label is '$enforce', want restricted"
ver=$(kc get ns "$NS" -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce-version}')
[[ -n "$ver" && "$ver" != "latest" ]] || fail "enforce-version is '$ver', pin it (for example $PSA_VERSION)"

want=$(kc -n "$NS" get deploy web -o jsonpath='{.spec.replicas}')
ready=$(kc -n "$NS" get deploy web -o jsonpath='{.status.readyReplicas}')
updated=$(kc -n "$NS" get deploy web -o jsonpath='{.status.updatedReplicas}')
[[ "${ready:-0}" == "$want" && "${updated:-0}" == "$want" ]] || fail "web has ${ready:-0}/$want ready and ${updated:-0} updated replicas"

nonroot=$(kc -n "$NS" get deploy web -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}{.spec.template.spec.containers[0].securityContext.runAsNonRoot}')
[[ "$nonroot" == *true* ]] || fail "web template does not set runAsNonRoot: true"

if kc -n "$NS" run psa-probe --image="$BUSYBOX_IMAGE" --dry-run=server -- sleep 1 >/dev/null 2>&1; then
  fail "a pod with no securityContext was admitted; restricted is not enforced"
fi
pass "restricted enforced and web compliant"
