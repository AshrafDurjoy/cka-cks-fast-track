#!/usr/bin/env bash
# Install kwok (fake nodes) and one scheduler arm into the bake-off kind cluster, all pinned.
# kwok steps checked against the kwok in-cluster page (sweep 66); Volcano and KAI chart names and repos
# are from memory, not checked. Status: not run.
#   KWOK_VERSION=v0.x VOLCANO_CHART_VERSION=1.x ./install-arm.sh volcano
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ARM="${1:?arm: kueue | volcano | kai}"
CTX="${KUBE_CONTEXT:-kind-bakeoff}"
need() { [[ -n "${!1:-}" ]] || { echo "Set $1 (pin it)." >&2; exit 1; }; }
k() { kubectl --context "$CTX" "$@"; }

need KWOK_VERSION
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 4000 10 "scheduler bakeoff" 4096
REL="https://github.com/kubernetes-sigs/kwok/releases/download/${KWOK_VERSION}"
k apply -f "$REL/kwok.yaml"
k apply -f "$REL/stage-fast.yaml"
k create namespace bakeoff --dry-run=client -o yaml | k apply -f -

case "$ARM" in
  kueue)
    need KUEUE_VERSION
    "$HERE/../../ai-infra/kueue-tas/install.sh" "$CTX"
    k apply --server-side -f "$HERE/kueue-queue.yaml"
    ;;
  volcano)
    need VOLCANO_CHART_VERSION
    helm repo add volcano-sh https://volcano-sh.github.io/helm-charts >/dev/null 2>&1 || true
    helm upgrade --install volcano volcano-sh/volcano --kube-context "$CTX" -n volcano-system \
      --create-namespace --version "$VOLCANO_CHART_VERSION" --wait
    ;;
  kai)
    need KAI_CHART_VERSION
    helm upgrade --install kai-scheduler oci://ghcr.io/nvidia/kai-scheduler/kai-scheduler --kube-context "$CTX" \
      -n kai-scheduler --create-namespace --version "$KAI_CHART_VERSION" --wait
    ;;
  *) echo "unknown arm $ARM" >&2; exit 1 ;;
esac
echo "arm $ARM ready in $CTX"
