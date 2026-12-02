#!/usr/bin/env bash
# Delete the bare-metal lab VMs and the bm kubeconfig context. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
for n in bm-cp bm-w1 bm-w2; do
  limactl delete --force "$n" 2>/dev/null || true
done
kubectl config delete-context bm 2>/dev/null || true
rm -rf "$HERE/.work"
echo "bm lab removed"
