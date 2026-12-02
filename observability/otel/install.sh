#!/usr/bin/env bash
# Installs Tempo (single binary) and the OpenTelemetry Collector into namespace otel. Status: not run.
# Refuses to run until both chart versions are pinned in observability/versions.env.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../versions.env
source "$here/versions.env"
CTX="${KUBE_CONTEXT:-kind-cka}"
for v in OTEL_COLLECTOR_CHART_VERSION TEMPO_CHART_VERSION; do
  if [[ -z "${!v:-}" ]]; then
    echo "Set $v in observability/versions.env first (helm search repo ... --versions | head)." >&2
    exit 1
  fi
done
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 4000 10 "OpenTelemetry plus Tempo" 4096
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts >/dev/null 2>&1 || true
helm repo add grafana https://grafana.github.io/helm-charts >/dev/null 2>&1 || true
helm repo update open-telemetry grafana >/dev/null
helm upgrade --install tempo grafana/tempo --kube-context "$CTX" -n otel --create-namespace \
  --version "$TEMPO_CHART_VERSION" --wait
helm upgrade --install otel open-telemetry/opentelemetry-collector --kube-context "$CTX" -n otel \
  --version "$OTEL_COLLECTOR_CHART_VERSION" -f "$here/otel/collector-values.yaml" --wait
kubectl --context "$CTX" apply -f "$here/rules/cardinality.yaml"
echo "Installed. Port-forward: kubectl -n otel port-forward svc/otel-opentelemetry-collector 4318"
