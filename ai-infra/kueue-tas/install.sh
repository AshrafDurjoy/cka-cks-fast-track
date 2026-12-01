#!/usr/bin/env bash
# Installs Kueue (pinned) into a cluster context. Release URL from memory, not checked. Status: not run.
#   KUEUE_VERSION=v0.21.x ./install.sh [context]
set -euo pipefail
CTX="${1:-${KUBE_CONTEXT:-kind-tas}}"
KUEUE_VERSION="${KUEUE_VERSION:-}"
[[ -n "$KUEUE_VERSION" ]] || { echo "Set KUEUE_VERSION (pin it, for example a v0.21 patch release)." >&2; exit 1; }
kubectl --context "$CTX" apply --server-side \
  -f "https://github.com/kubernetes-sigs/kueue/releases/download/${KUEUE_VERSION}/manifests.yaml"
kubectl --context "$CTX" -n kueue-system rollout status deploy/kueue-controller-manager --timeout=180s
echo "Kueue ${KUEUE_VERSION} ready in ${CTX}"
