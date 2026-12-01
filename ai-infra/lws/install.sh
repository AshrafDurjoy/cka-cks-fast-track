#!/usr/bin/env bash
# Installs the LeaderWorkerSet controller (pinned) and creates namespace lws-lab. Release URL from memory,
# not checked; LWS docs list v1.0.0 as stable (sweep 55). Status: not run.
#   LWS_VERSION=v1.0.0 ./install.sh
set -euo pipefail
CTX="${KUBE_CONTEXT:-kind-cka}"
LWS_VERSION="${LWS_VERSION:-}"
[[ -n "$LWS_VERSION" ]] || { echo "Set LWS_VERSION (pin it, for example v1.0.0)." >&2; exit 1; }
kubectl --context "$CTX" apply --server-side \
  -f "https://github.com/kubernetes-sigs/lws/releases/download/${LWS_VERSION}/manifests.yaml"
kubectl --context "$CTX" -n lws-system rollout status deploy/lws-controller-manager --timeout=180s
kubectl --context "$CTX" create namespace lws-lab --dry-run=client -o yaml | kubectl --context "$CTX" apply -f -
echo "LWS ${LWS_VERSION} ready"
