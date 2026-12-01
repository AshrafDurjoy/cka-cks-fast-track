#!/usr/bin/env bash
# Stage 1: serve a small model on kind (CPU only). Not run yet.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
MODEL="${MODEL:-qwen2.5:0.5b}"   # model name from memory, check it exists on ollama.com
case "${1:-up}" in
  up)
    kubectl apply -f "$HERE/namespace.yaml" -f "$HERE/pvc.yaml" -f "$HERE/deployment.yaml" -f "$HERE/service.yaml"
    kubectl -n llm rollout status deploy/ollama --timeout=300s
    kubectl -n llm exec deploy/ollama -- ollama pull "$MODEL"
    echo "Port-forward in another shell: kubectl -n llm port-forward svc/ollama 11434:80"
    echo "Then ask it with the request shown in README.md"
    ;;
  lock)
    kubectl apply -f "$HERE/networkpolicy.yaml"
    echo "Test: a pod without role=client must time out; with role=client must work."
    ;;
  down)
    kubectl delete ns llm --ignore-not-found
    ;;
  *) echo "usage: run.sh up|lock|down"; exit 1 ;;
esac
