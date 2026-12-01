#!/usr/bin/env bash
# Restores the drop-in from the backup taken by setup.sh and restarts the kubelet. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-w1 -- bash -s <<'EOF'
set -euo pipefail
if [ -f /root/cka-ts-02/10-kubeadm.conf.bak ]; then
  cp /root/cka-ts-02/10-kubeadm.conf.bak "$(cat /root/cka-ts-02/dropin.path)"
  rm -rf /root/cka-ts-02
  echo "drop-in restored from backup"
fi
systemctl daemon-reload
systemctl enable --now kubelet
systemctl restart kubelet
EOF
