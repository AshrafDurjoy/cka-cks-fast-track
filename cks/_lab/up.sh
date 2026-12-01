#!/usr/bin/env bash
# Create the kind cluster `cks` (context kind-cks). Status: not run.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$LAB_DIR/../.." && pwd)"
# shellcheck source-path=SCRIPTDIR source=../../labs/versions.env
source "$REPO_ROOT/labs/versions.env"
CLUSTER_NAME=cks

for tool in kind kubectl docker; do
  command -v "$tool" >/dev/null || { echo "missing $tool on PATH" >&2; exit 1; }
done
docker info >/dev/null 2>&1 || { echo "docker is not reachable, start Colima first" >&2; exit 1; }

if kind get clusters 2>/dev/null | grep -qx "$CLUSTER_NAME"; then
  echo "cluster $CLUSTER_NAME already exists"
  kubectl --context "kind-$CLUSTER_NAME" get nodes
  exit 0
fi

# The apiserver writes audit.log here through the node container mount.
mkdir -p "$LAB_DIR/audit-logs"

# kind resolves relative extraMounts hostPath values against the current directory.
cd "$LAB_DIR"
kind create cluster \
  --name "$CLUSTER_NAME" \
  --image "$KIND_NODE_IMAGE" \
  --config kind-cks.yaml \
  --wait 180s

kubectl --context "kind-$CLUSTER_NAME" get nodes -o wide
docker exec "$CLUSTER_NAME-control-plane" ls -l /var/log/kubernetes/audit
echo "cluster $CLUSTER_NAME is up, context kind-$CLUSTER_NAME"
