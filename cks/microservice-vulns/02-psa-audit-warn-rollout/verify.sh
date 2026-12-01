#!/usr/bin/env bash
# Test for scenario 02. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-02

label() { kc get ns "$NS" -o jsonpath="{.metadata.labels.pod-security\.kubernetes\.io/$1}"; }
for mode in enforce audit warn; do
  [ "$(label "$mode")" = "restricted" ] || fail "$mode label is '$(label "$mode")', want restricted"
  v=$(label "$mode-version")
  [[ -n "$v" && "$v" != "latest" ]] || fail "$mode-version is '$v', pin it (for example $PSA_VERSION)"
done

for d in frontend legacy-agent; do
  want=$(kc -n "$NS" get deploy "$d" -o jsonpath='{.spec.replicas}')
  ready=$(kc -n "$NS" get deploy "$d" -o jsonpath='{.status.readyReplicas}')
  [ "${ready:-0}" = "$want" ] || fail "$d has ${ready:-0}/$want ready replicas"
done

out=$(kc label --dry-run=server --overwrite ns "$NS" pod-security.kubernetes.io/enforce=restricted 2>&1)
if grep -qi '^warning' <<<"$out"; then
  fail "dry run still warns: $(grep -i '^warning' <<<"$out" | head -1)"
fi
pass "restricted enforced, audited and warned with no violating pods"
