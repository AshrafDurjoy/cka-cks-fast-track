#!/usr/bin/env bash
# End to end on kind: install Argo Rollouts (pinned), create namespace and the code ConfigMap, run the
# functional drill, clean up. Release URL and version not checked. Needs network. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
ARGO_ROLLOUTS_VERSION="${ARGO_ROLLOUTS_VERSION:-}"
[[ -n "$ARGO_ROLLOUTS_VERSION" ]] || fail "set ARGO_ROLLOUTS_VERSION (pin it; see observability/rollouts/README.md)"
ensure_ns argo-rollouts
kc -n argo-rollouts apply -f "https://github.com/argoproj/argo-rollouts/releases/download/${ARGO_ROLLOUTS_VERSION}/install.yaml" >/dev/null
kc -n argo-rollouts rollout status deploy/argo-rollouts --timeout=180s >/dev/null
ensure_ns vllm-upgrade
trap 'kc delete ns vllm-upgrade --ignore-not-found --wait=false >/dev/null' EXIT
kc -n vllm-upgrade create configmap vllm-demo-code \
  --from-file="$HERE/cpu-demo/server.py" --from-file="$HERE/cpu-demo/probe.py" --dry-run=client -o yaml | kc apply -f - >/dev/null
"$HERE/tests/functional.sh"
