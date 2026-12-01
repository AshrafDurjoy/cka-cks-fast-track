#!/usr/bin/env bash
# An upgrade cannot be rolled back with kubeadm. Reset means rebuilding the lab, so it asks first. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ "${CONFIRM_REBUILD:-}" != "1" ]]; then
  echo "To repeat the upgrade drill, rebuild the kubeadm lab (deletes both VMs):"
  echo "  CONFIRM_REBUILD=1 $0"
  exit 0
fi
"$HERE/../../../labs/kubeadm/down.sh"
"$HERE/../../../labs/kubeadm/up.sh"
