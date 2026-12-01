#!/usr/bin/env bash
# Installs cert-manager, Knative Serving (for Serverless mode), KEDA and KServe on kind, then creates
# namespace kserve-lab. Refuses to run until every version in versions.env is pinned. URLs and chart
# names from memory, not checked. Needs network on the M1. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=versions.env
source "$HERE/versions.env"
CTX="${KUBE_CONTEXT:-kind-cka}"
for v in CERT_MANAGER_VERSION KNATIVE_VERSION KEDA_CHART_VERSION KSERVE_VERSION; do
  [[ -n "${!v:-}" ]] || { echo "Pin $v in ai-infra/kserve/versions.env first." >&2; exit 1; }
done
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 5000 15 "KServe plus Knative on kind" 6144
k() { kubectl --context "$CTX" "$@"; }

k apply -f "https://github.com/cert-manager/cert-manager/releases/download/${CERT_MANAGER_VERSION}/cert-manager.yaml"
k -n cert-manager rollout status deploy/cert-manager-webhook --timeout=180s
k apply -f "https://github.com/knative/serving/releases/download/knative-${KNATIVE_VERSION}/serving-crds.yaml"
k apply -f "https://github.com/knative/serving/releases/download/knative-${KNATIVE_VERSION}/serving-core.yaml"
k apply -f "https://github.com/knative/net-kourier/releases/download/knative-${KNATIVE_VERSION}/kourier.yaml"
k patch configmap/config-network -n knative-serving --type merge \
  -p '{"data":{"ingress-class":"kourier.ingress.networking.knative.dev"}}'
helm repo add kedacore https://kedacore.github.io/charts >/dev/null 2>&1 || true
helm upgrade --install keda kedacore/keda --kube-context "$CTX" -n keda --create-namespace \
  --version "$KEDA_CHART_VERSION" --wait
helm upgrade --install kserve-crd oci://ghcr.io/kserve/charts/kserve-crd --kube-context "$CTX" \
  --version "$KSERVE_VERSION" --wait
helm upgrade --install kserve oci://ghcr.io/kserve/charts/kserve --kube-context "$CTX" -n kserve \
  --create-namespace --version "$KSERVE_VERSION" --wait
k create namespace kserve-lab --dry-run=client -o yaml | k apply -f -
echo "Installed. Apply isvc-raw-keda.yaml and isvc-serverless.yaml, then run verify.sh."
