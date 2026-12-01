#!/usr/bin/env bash
# Restores kube-apiserver.yaml from the backup taken by setup.sh. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
if [ -f /root/cka-ts-04/kube-apiserver.yaml.bak ]; then
  cp /root/cka-ts-04/kube-apiserver.yaml.bak /etc/kubernetes/manifests/kube-apiserver.yaml
  rm -rf /root/cka-ts-04
  echo "kube-apiserver manifest restored"
fi
EOF
