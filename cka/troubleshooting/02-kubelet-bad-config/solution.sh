#!/usr/bin/env bash
# Reference fix: correct the --config path in the kubeadm drop-in, reload systemd, restart kubelet.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-w1 -- bash -s <<'EOF'
set -euo pipefail
journalctl -u kubelet --no-pager | grep -m1 -i 'kubelet-config.yaml' || true
dropin="$(systemctl show kubelet -p DropInPaths --value | tr ' ' '\n' | grep '10-kubeadm.conf' | head -1)"
sed -i 's#--config=/var/lib/kubelet/kubelet-config.yaml#--config=/var/lib/kubelet/config.yaml#' "$dropin"
systemctl daemon-reload
systemctl restart kubelet
systemctl is-active kubelet
EOF
