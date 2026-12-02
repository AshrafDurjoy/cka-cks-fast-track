#!/usr/bin/env bash
# End to end on kind: install KEDA (pinned chart), load the CPU stand-in server code, apply the demo
# (warm pool, server, ScaledObject), check KEDA created its HPA, run verify.sh, clean up. Chart name and
# HPA naming from memory, not checked. Needs network. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$ROOT/lib/common.sh"
KEDA_CHART_VERSION="${KEDA_CHART_VERSION:-}"
[[ -n "$KEDA_CHART_VERSION" ]] || fail "set KEDA_CHART_VERSION (pin it)"
helm repo add kedacore https://kedacore.github.io/charts >/dev/null 2>&1 || true
helm upgrade --install keda kedacore/keda --kube-context "${KUBE_CONTEXT:-kind-cka}" -n keda --create-namespace \
  --version "$KEDA_CHART_VERSION" --wait >/dev/null
ensure_ns predictive-lab
trap 'kc delete ns predictive-lab --ignore-not-found --wait=false >/dev/null; kc delete priorityclass warm-pool --ignore-not-found >/dev/null' EXIT
kc -n predictive-lab create configmap server-code --from-file="$ROOT/ai-infra/vllm-upgrade/cpu-demo/server.py" \
  --dry-run=client -o yaml | kc apply -f - >/dev/null
kc apply -f "$HERE/demo.yaml" >/dev/null
wait_for 120 kc -n predictive-lab get hpa keda-hpa-server || fail "KEDA did not create its HPA"
"$HERE/verify.sh"
