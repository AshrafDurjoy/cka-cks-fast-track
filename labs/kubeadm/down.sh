#!/usr/bin/env bash
# Destroys the kubeadm lab VMs and the host kubeconfig. Status: not run.
# Usage: down.sh            (deletes k8s-cp and k8s-w1)
#        KEEP_KUBECONFIG=1 down.sh
set -euo pipefail

NODES=(k8s-w1 k8s-cp)
KUBECONFIG_OUT="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"

command -v limactl >/dev/null || { echo "limactl not found (it ships with: brew install colima lima)" >&2; exit 1; }

existing="$(limactl list -q 2>/dev/null || true)"
for n in "${NODES[@]}"; do
  if grep -qx "$n" <<<"$existing"; then
    echo "deleting VM $n"
    limactl stop -f "$n" >/dev/null 2>&1 || true
    limactl delete -f "$n"
  else
    echo "VM $n not present"
  fi
done

if [[ "${KEEP_KUBECONFIG:-0}" != "1" && -f "$KUBECONFIG_OUT" ]]; then
  rm -f "$KUBECONFIG_OUT"
  echo "removed $KUBECONFIG_OUT"
fi
echo "kubeadm lab down"
