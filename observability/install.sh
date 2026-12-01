#!/usr/bin/env bash
# Installs kube-prometheus-stack into namespace monitoring and loads our rules. Status: not run.
# Usage: observability/install.sh            (refuses to run without a pinned chart version)
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=versions.env
source "$here/versions.env"
CTX="${KUBE_CONTEXT:-kind-cka}"

if [[ -z "${KPS_CHART_VERSION:-}" ]]; then
  echo "Set KPS_CHART_VERSION in observability/versions.env first (pin it, never install 'latest')." >&2
  echo "Find one: helm search repo prometheus-community/kube-prometheus-stack --versions | head" >&2
  exit 1
fi

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo update prometheus-community
helm upgrade --install kps prometheus-community/kube-prometheus-stack \
  --kube-context "$CTX" --namespace monitoring --create-namespace \
  --version "$KPS_CHART_VERSION" -f "$here/values-kind.yaml" --wait --timeout 10m
kubectl --context "$CTX" apply -f "$here/rules/"
kubectl --context "$CTX" -n monitoring get pods
echo "Prometheus: kubectl --context $CTX -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090"
echo "Grafana:    kubectl --context $CTX -n monitoring port-forward svc/kps-grafana 3000:80"
echo "Service names depend on the release name and chart version (not checked): kubectl -n monitoring get svc"
