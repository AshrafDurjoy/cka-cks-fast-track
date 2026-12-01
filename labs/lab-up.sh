#!/usr/bin/env bash
# Starts Colima if needed and creates the kind cluster. Idempotent.
# Usage: labs/lab-up.sh [--name cka] [--config labs/kind-config.yaml]
# Status: not run
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source-path=SCRIPTDIR source=versions.env
source "$here/versions.env"

name=cka
config="$here/kind-config.yaml"
while (($#)); do
  case "$1" in
    --name) name=$2; shift 2 ;;
    --config) config=$2; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ ! "$name" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then
  echo "invalid cluster name: $name (lowercase letters, digits, dashes)" >&2
  exit 2
fi

"$here/preflight.sh"

if ! colima status >/dev/null 2>&1; then
  colima start --cpu "$COLIMA_CPU" --memory "$COLIMA_MEMORY" --disk "$COLIMA_DISK"
fi

if kind get clusters 2>/dev/null | grep -qx "$name"; then
  echo "cluster $name already exists"
else
  kind create cluster --name "$name" --config "$config" --image "$KIND_NODE_IMAGE" --wait 180s
fi

kubectl --context "kind-$name" wait --for=condition=Ready nodes --all --timeout=180s
kubectl --context "kind-$name" get nodes -o wide
