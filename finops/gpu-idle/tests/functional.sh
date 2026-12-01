#!/usr/bin/env bash
# Functional on kind: a stand-in notebook Deployment nb-alice in namespace ml; the reaper (fed the fake
# export, because kind has no GPUs) annotates it and scales it to zero. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
CTX="${KUBE_CONTEXT:-kind-cka}"
ensure_ns ml
trap 'kc delete ns ml --ignore-not-found --wait=false >/dev/null' EXIT
kc -n ml create deployment nb-alice --image=busybox:1.36.1 -- sleep 3600 >/dev/null
kc -n ml rollout status deploy/nb-alice --timeout=90s >/dev/null
cd "$HERE"
python3 fake/make_samples.py > fake/samples.json
python3 report.py fake/samples.json --apply --owner nb-alice --context "$CTX" >/dev/null
[[ "$(kc -n ml get deploy nb-alice -o jsonpath='{.spec.replicas}')" == 0 ]] || fail "nb-alice not scaled to zero"
kc -n ml get deploy nb-alice -o jsonpath='{.metadata.annotations}' | grep -q 'gpu-idle/scaled-at-idle-s' \
  || fail "nb-alice not annotated"
pass "idle notebook annotated and scaled to zero"
