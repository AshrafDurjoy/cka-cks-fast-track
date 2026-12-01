#!/usr/bin/env bash
# Reference fix: read the container log on the node, fix the flag in the manifest. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
crictl ps -a --name kube-apiserver | head -3 || true
tail -n 5 /var/log/pods/kube-system_kube-apiserver-*/kube-apiserver/*.log 2>/dev/null || true
sed -i 's#- --authorization-modes=Node,RBAC#- --authorization-mode=Node,RBAC#' /etc/kubernetes/manifests/kube-apiserver.yaml
grep -n -- '--authorization-mode' /etc/kubernetes/manifests/kube-apiserver.yaml
EOF
echo "manifest fixed; the API server is back in 30 to 90 seconds"
