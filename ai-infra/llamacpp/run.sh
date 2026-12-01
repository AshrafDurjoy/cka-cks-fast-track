#!/usr/bin/env bash
# up: create namespace, PVC and download the model; then start the server.
# bench: port-forward and run tools/python/bench.py. down: delete the namespace (and the weights).
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
CTX="${KUBE_CONTEXT:-kind-cka}"
K=(kubectl --context "$CTX")

case "${1:-}" in
  up)
    "${K[@]}" apply -f "$HERE/base.yaml"
    url="$("${K[@]}" -n llm get configmap model-source -o jsonpath='{.data.MODEL_URL}')"
    if [[ "$url" == *"<org>"* ]]; then
      echo "Set MODEL_URL first: kubectl -n llm edit configmap model-source" >&2
      exit 1
    fi
    "${K[@]}" apply -f "$HERE/job-download.yaml"
    "${K[@]}" -n llm wait --for=condition=complete job/download-model --timeout=1800s
    "${K[@]}" apply -f "$HERE/server.yaml"
    "${K[@]}" -n llm rollout status deploy/llama --timeout=600s
    ;;
  bench)
    "${K[@]}" -n llm port-forward svc/llama 8080:80 >/dev/null 2>&1 &
    pf=$!
    trap 'kill $pf' EXIT
    sleep 3
    cd "$ROOT"
    python3 -m tools.python.bench --url http://127.0.0.1:8080/v1/chat/completions \
      --model local --prompts "$HERE/prompts.txt" --runs "${RUNS:-20}" --max-tokens "${MAX_TOKENS:-128}"
    ;;
  down)
    "${K[@]}" delete ns llm --ignore-not-found
    ;;
  *)
    echo "usage: $0 up|bench|down" >&2
    exit 2
    ;;
esac
