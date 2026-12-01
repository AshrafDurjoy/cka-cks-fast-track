#!/usr/bin/env bash
# Installs Kubeflow Trainer v2 (controller and the built-in runtimes) and Kueue, both pinned.
# Kustomize paths from memory, not checked; see the Trainer installation guide. Status: not run.
#   TRAINER_VERSION=v2.x.y KUEUE_VERSION=v0.21.x ./install.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CTX="${KUBE_CONTEXT:-kind-cka}"
TRAINER_VERSION="${TRAINER_VERSION:-}"
[[ -n "$TRAINER_VERSION" ]] || { echo "Set TRAINER_VERSION (pin it; v2.4 or later for workload-aware scheduling)." >&2; exit 1; }
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 4000 10 "Kubeflow trainer" 4096
kubectl --context "$CTX" apply --server-side \
  -k "github.com/kubeflow/trainer.git/manifests/overlays/manager?ref=${TRAINER_VERSION}"
kubectl --context "$CTX" -n kubeflow-system rollout status deploy/kubeflow-trainer-controller-manager --timeout=180s
kubectl --context "$CTX" apply --server-side \
  -k "github.com/kubeflow/trainer.git/manifests/overlays/runtimes?ref=${TRAINER_VERSION}"
"$HERE/../kueue-tas/install.sh" "$CTX"
echo "Trainer ${TRAINER_VERSION} and Kueue ready"
