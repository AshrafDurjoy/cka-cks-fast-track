#!/usr/bin/env bash
# Project 1 on kind: up, demo or down, by chaining the lesson scripts. Status: not run.
#   portfolio/01-ai-ready-eks/p1.sh up|demo|down
# The Argo Rollouts version is not pinned here (see observability/rollouts/README.md); set ROLLOUTS_VERSION.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ROLLOUTS_VERSION="${ROLLOUTS_VERSION:-}"

case "${1:-}" in
  up)
    start=$(date +%s)
    "$ROOT/labs/lab-up.sh"
    "$ROOT/observability/install.sh"
    "$ROOT/gitops/argocd/install.sh"
    "$ROOT/ai-infra/llamacpp/run.sh" up
    echo "p1 up in $(( $(date +%s) - start )) s (record this in the numbers table)"
    ;;
  demo)
    [ -n "$ROLLOUTS_VERSION" ] || { echo "set ROLLOUTS_VERSION (a tag from the argo-rollouts releases page)" >&2; exit 2; }
    kubectl create namespace argo-rollouts --dry-run=client -o yaml | kubectl apply -f -
    kubectl -n argo-rollouts apply -f "https://github.com/argoproj/argo-rollouts/releases/download/$ROLLOUTS_VERSION/install.yaml"
    kubectl create namespace demo-web --dry-run=client -o yaml | kubectl apply -f -
    kubectl -n demo-web apply -f "$ROOT/observability/rollouts/analysis-error-ratio.yaml"
    kubectl -n demo-web apply -f "$ROOT/observability/rollouts/demo-web-rollout.yaml"
    echo "Now follow observability/rollouts/README.md 'Break it' to ship a bad version and time the rollback."
    "$ROOT/ai-infra/llamacpp/run.sh" bench
    ;;
  down)
    "$ROOT/labs/lab-down.sh"
    ;;
  *)
    sed -n '2,4p' "$0"; exit 2 ;;
esac
