#!/usr/bin/env bash
# GPU session 1 driver. Status: not run. Costs money from 'up' until 'down'.
#   preflight  check the budget alarm, versions and the cluster before spending anything
#   up         install the NVIDIA device plugin, deploy vLLM, wait for it
#   bench      run tools/python/bench.py with the GPU hourly price
#   down       delete the serving namespace (then destroy the node group with Terraform)
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# shellcheck source=versions.env
source "$HERE/versions.env"
CTX="${KUBE_CONTEXT:?set KUBE_CONTEXT to the EKS lab context}"
K=(kubectl --context "$CTX")

preflight() {
  aws budgets describe-budgets --account-id "$(aws sts get-caller-identity --query Account --output text)" \
    --query 'Budgets[].BudgetName' --output text | grep -q . || { echo "No AWS budget found. Apply terraform/eks-lab budget first." >&2; exit 1; }
  [[ -n "$NVIDIA_DEVICE_PLUGIN_CHART_VERSION" ]] || { echo "Set NVIDIA_DEVICE_PLUGIN_CHART_VERSION in versions.env" >&2; exit 1; }
  [[ -n "$GPU_HOURLY_PRICE_USD" ]] || { echo "Set GPU_HOURLY_PRICE_USD in versions.env" >&2; exit 1; }
  "${K[@]}" get nodes -l accelerator=gpu --no-headers | grep -q . || { echo "No node labelled accelerator=gpu. Enable the gpu node group in terraform/eks-lab." >&2; exit 1; }
  echo "Preflight OK. Start time: $(date -u '+%Y-%m-%dT%H:%MZ'). Write it in docs/gpu-spend.md now."
}

case "${1:-}" in
  preflight) preflight ;;
  up)
    preflight
    helm repo add nvdp https://nvidia.github.io/k8s-device-plugin >/dev/null 2>&1 || true
    helm repo update nvdp
    helm upgrade --install nvdp nvdp/nvidia-device-plugin --kube-context "$CTX" \
      --namespace nvidia-device-plugin --create-namespace --version "$NVIDIA_DEVICE_PLUGIN_CHART_VERSION" --wait
    "${K[@]}" get nodes -l accelerator=gpu -o jsonpath='{range .items[*]}{.metadata.name}{" gpus="}{.status.allocatable.nvidia\.com/gpu}{"\n"}{end}'
    "${K[@]}" apply -f "$HERE/vllm.yaml"
    "${K[@]}" -n gpu-serve rollout status deploy/vllm --timeout=1200s
    ;;
  bench)
    "${K[@]}" -n gpu-serve port-forward svc/vllm 8000:80 >/dev/null 2>&1 &
    pf=$!
    trap 'kill $pf' EXIT
    sleep 3
    cd "$ROOT"
    python3 -m tools.python.bench --url http://127.0.0.1:8000/v1/chat/completions --model local \
      --prompts ai-infra/llamacpp/prompts.txt --runs "${RUNS:-40}" --max-tokens "${MAX_TOKENS:-128}" \
      --gpu-hourly-price "$GPU_HOURLY_PRICE_USD"
    ;;
  down)
    "${K[@]}" delete ns gpu-serve --ignore-not-found
    echo "Now remove the GPU node group: comment it out in terraform/eks-lab/main.tf and terraform apply, or terraform destroy."
    echo "End time: $(date -u '+%Y-%m-%dT%H:%MZ'). Record it and the bill line in docs/gpu-spend.md."
    ;;
  *) echo "usage: $0 preflight|up|bench|down" >&2; exit 2 ;;
esac
