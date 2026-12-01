#!/usr/bin/env bash
# Removes the test Deployment. Undoing the upgrade needs a lab rebuild, so it asks first. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CTX="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
kubectl --context "$CTX" -n default delete deploy cka-ca-03-web --ignore-not-found
if [[ "${CONFIRM_REBUILD:-}" == "1" ]]; then
  "$HERE/../../../labs/kubeadm/down.sh"
  "$HERE/../../../labs/kubeadm/up.sh"
else
  echo "To repeat the upgrade drills, rebuild the lab: CONFIRM_REBUILD=1 $0"
fi
