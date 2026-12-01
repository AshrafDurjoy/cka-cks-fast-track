#!/usr/bin/env bash
# Functional for B81 on the M1: install only the standard Gateway API CRDs on kind cluster cka, then ask the API server to
# validate the converted objects with a server side dry run. That checks every field name in the output, including the ones the
# unit tests could not (listener tls.mode and certificateRefs). No gateway implementation is needed. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CTX="${KUBE_CONTEXT:-kind-cka}"
GATEWAY_API_VERSION="${GATEWAY_API_VERSION:-v1.2.1}"   # same pin as cka/networking/09-gateway-httproute
fail() { echo "FAIL: $1" >&2; exit 1; }
k() { kubectl --context "$CTX" "$@"; }
OUT="$(mktemp -d "${TMPDIR:-/tmp}/ing2gw-func.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT

k apply -f "https://github.com/kubernetes-sigs/gateway-api/releases/download/${GATEWAY_API_VERSION}/standard-install.yaml" >/dev/null
k wait --for=condition=Established crd/httproutes.gateway.networking.k8s.io crd/gateways.gateway.networking.k8s.io --timeout=60s >/dev/null
k create namespace shop --dry-run=client -o yaml | k apply -f - >/dev/null

rc=0; python3 "$HERE/converter.py" --gateway-class demo "$HERE/fake/ingresses.json" > "$OUT/out.yaml" 2>/dev/null || rc=$?
[[ $rc -le 1 ]] || fail "converter failed with $rc"
k apply --dry-run=server -f "$OUT/out.yaml" || fail "the API server rejected the converted objects"
echo "PASS: the API server accepts the converted Gateway and HTTPRoutes (server side dry run)"
