#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CLUSTER="${CLUSTER:-cka}"
colima status >/dev/null 2>&1 || colima start --cpu 4 --memory 8 --disk 60
if ! kind get clusters | grep -qx "$CLUSTER"; then
  kind create cluster --name "$CLUSTER" --config "$ROOT/labs/kind-config.yaml"
fi
kubectl config use-context "kind-$CLUSTER"
kubectl get nodes
