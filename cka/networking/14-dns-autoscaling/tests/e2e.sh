#!/usr/bin/env bash
# End to end for B93: compare what the tool predicts with what a live cluster runs.
# Status: not run. Needs a cluster that has the coredns-autoscaler ConfigMap (AKS has it; kind does not, from memory, not checked).
# Skips with exit 0 when no cluster answers or the ConfigMap is absent.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
if ! kubectl get --raw /readyz >/dev/null 2>&1; then echo "SKIP: no cluster answers"; exit 0; fi
if ! kubectl -n kube-system get configmap coredns-autoscaler >/dev/null 2>&1; then echo "SKIP: no coredns-autoscaler ConfigMap here"; exit 0; fi
f="$(mktemp "${TMPDIR:-/tmp}/cpa.XXXXXX")"
trap 'rm -f "$f"' EXIT
kubectl -n kube-system get configmap coredns-autoscaler -o yaml > "$f"
nodes="$(kubectl get nodes --no-headers | wc -l | tr -d ' ')"
cores="$(kubectl get nodes -o jsonpath='{range .items[*]}{.status.capacity.cpu}{"\n"}{end}' | awk '{s+=$1} END {print s}')"
python3 "$HERE/dns_scale.py" "$f" --nodes "$nodes" --cores-per-node "$(( cores / nodes ))"
kubectl -n kube-system get deployment coredns -o jsonpath='the cluster runs {.status.replicas} CoreDNS replicas{"\n"}'
echo "compare the two numbers (integer division of cores per node can differ by a little)"
