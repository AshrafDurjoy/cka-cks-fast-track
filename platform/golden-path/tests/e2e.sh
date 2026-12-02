#!/usr/bin/env bash
# End to end on kind: install Crossplane v2 and the patch-and-transform function, apply the TeamSpace
# API, request payments-dev, and check the namespace, quota and policy appear. Needs network for the
# chart and package pulls (M1 only, not the build laptop). Versions not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
CTX="${KUBE_CONTEXT:-kind-cka}"
CROSSPLANE_CHART_VERSION="${CROSSPLANE_CHART_VERSION:-2.1.0}"
FN_PKG="${FN_PKG:-xpkg.crossplane.io/crossplane-contrib/function-patch-and-transform:v0.8.2}"

helm repo add crossplane-stable https://charts.crossplane.io/stable >/dev/null 2>&1 || true
helm upgrade --install crossplane crossplane-stable/crossplane --kube-context "$CTX" \
  -n crossplane-system --create-namespace --version "$CROSSPLANE_CHART_VERSION" --wait >/dev/null
kc apply -f - >/dev/null <<EOF
apiVersion: pkg.crossplane.io/v1beta1
kind: Function
metadata:
  name: function-patch-and-transform
spec:
  package: ${FN_PKG}
EOF
wait_for 180 kc wait --for=condition=Healthy function/function-patch-and-transform --timeout=5s
kc apply -f "$HERE/crossplane/xrd.yaml" >/dev/null
wait_for 60 kc wait --for=condition=Established xrd/teamspaces.platform.ashrafdurjoy.dev --timeout=5s
kc apply -f "$HERE/crossplane/composition.yaml" -f "$HERE/crossplane/example-teamspace.yaml" >/dev/null
trap 'kc delete teamspace payments-dev --ignore-not-found >/dev/null' EXIT

wait_for 120 kc get ns payments-dev
[[ "$(kc get ns payments-dev -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}')" == restricted ]] \
  || fail "namespace is not restricted"
[[ "$(kc -n payments-dev get resourcequota default -o jsonpath='{.spec.hard.requests\.cpu}')" == 4 ]] \
  || fail "quota cpu is not 4"
kc -n payments-dev get networkpolicy default-deny-ingress >/dev/null || fail "default deny missing"
pass "TeamSpace payments-dev composed: restricted namespace, quota 4 CPU, default deny"
