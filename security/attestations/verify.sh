#!/usr/bin/env bash
# Functional test on kind with Kyverno: the released image is admitted in sec-att-01 (and its tag is
# rewritten to the digest); an image from the same registry without attestations is denied. Also times
# 20 admissions as the performance check. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
GOOD="${GOOD:?set GOOD to the released image tag, e.g. ghcr.io/ashrafdurjoy/demo-web:<sha12>}"
BAD="${BAD:-ghcr.io/ashrafdurjoy/unsigned:1.0}"
MAX_P95_MS="${MAX_P95_MS:-2000}"   # admission with signature checks, starting guess, not measured
NS=sec-att-01
fail() { echo "FAIL: $*" >&2; exit 1; }

kubectl create ns "$NS" --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl apply -f "$HERE/require-attestations.yaml" >/dev/null
kubectl -n "$NS" run good --image="$GOOD" --restart=Never -- sleep 60 >/dev/null || fail "signed image was denied"
img="$(kubectl -n "$NS" get pod good -o jsonpath='{.spec.containers[0].image}')"
[[ "$img" == *"@sha256:"* ]] || fail "image was not pinned to a digest ($img)"
if kubectl -n "$NS" run bad --image="$BAD" --restart=Never -- sleep 60 >/dev/null 2>&1; then
  fail "image without attestations was admitted"
fi
times=()
for i in $(seq 20); do
  t0=$(python3 -c 'import time;print(int(time.time()*1000))')
  kubectl -n "$NS" run "p$i" --image="$GOOD" --restart=Never --dry-run=server -o name >/dev/null
  t1=$(python3 -c 'import time;print(int(time.time()*1000))')
  times+=($((t1 - t0)))
done
p95="$(printf '%s\n' "${times[@]}" | sort -n | sed -n '19p')"
echo "admission p95 ${p95} ms (threshold ${MAX_P95_MS} ms)"
[[ "$p95" -le "$MAX_P95_MS" ]] || fail "admission slower than threshold"
kubectl delete ns "$NS" --wait=false >/dev/null
echo "PASS: signed and attested image admitted by digest, unsigned image denied"
