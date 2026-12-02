#!/usr/bin/env bash
# End to end for B92: read the live kubelet config of one node through the API server proxy and check it.
# Status: not run. Needs a cluster and rights to the node proxy. Skips with exit 0 when no cluster answers.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
if ! kubectl get --raw /readyz >/dev/null 2>&1; then echo "SKIP: no cluster answers"; exit 0; fi
node="${1:-$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')}"
mem="$(kubectl get node "$node" -o jsonpath='{.status.capacity.memory}')"
alloc="$(kubectl get node "$node" -o jsonpath='{.status.allocatable.memory}')"
f="$(mktemp "${TMPDIR:-/tmp}/configz.XXXXXX")"
trap 'rm -f "$f"' EXIT
kubectl get --raw "/api/v1/nodes/$node/proxy/configz" > "$f"
# the node reports capacity in Ki, for example 16384000Ki, which the tool reads as Ki
python3 "$HERE/evict_cfg.py" "$f" --memory "$mem"
echo "the node itself reports allocatable memory $alloc; compare it with the allocatable line above"
