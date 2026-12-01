#!/usr/bin/env bash
# Restores the known-good state: kubelet enabled and running on k8s-w1. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-w1 -- systemctl enable --now kubelet
echo "kubelet enabled and started on k8s-w1"
