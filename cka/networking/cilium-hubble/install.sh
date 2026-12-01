#!/usr/bin/env bash
# Installs Cilium (with Hubble and Hubble Relay) into the kind cluster "cilium" made from kind-config.yaml.
# Refuses to run until CILIUM_CHART_VERSION is pinned in versions.env. Helm value names are from memory of the
# Cilium chart, not checked. Needs network on the M1. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=versions.env
source "$HERE/versions.env"
CTX="${KUBE_CONTEXT:-kind-cilium}"
[[ -n "${CILIUM_CHART_VERSION:-}" ]] || { echo "Pin CILIUM_CHART_VERSION in cka/networking/cilium-hubble/versions.env first." >&2; exit 1; }
# shellcheck source=../../../lib/resources.sh
source "$HERE/../../../lib/resources.sh"
require_resources 4000 10 "Cilium and Hubble on kind" 4096

helm repo add cilium https://helm.cilium.io >/dev/null 2>&1 || true
helm repo update cilium >/dev/null
helm upgrade --install cilium cilium/cilium --kube-context "$CTX" -n kube-system \
  --version "$CILIUM_CHART_VERSION" \
  --set ipam.mode=kubernetes \
  --set hubble.enabled=true --set hubble.relay.enabled=true \
  --wait --timeout 10m
kubectl --context "$CTX" -n kube-system rollout status ds/cilium --timeout=300s
kubectl --context "$CTX" wait --for=condition=Ready nodes --all --timeout=300s
echo "Cilium ${CILIUM_CHART_VERSION} ready. Hubble CLI: brew install hubble, then cilium hubble port-forward (not run)."
