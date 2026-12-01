#!/usr/bin/env bash
# Reference fix: start the kubelet and enable it at boot. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-w1 -- systemctl status kubelet --no-pager || true
"$SSH" k8s-w1 -- systemctl enable --now kubelet
"$SSH" k8s-w1 -- systemctl is-active kubelet
