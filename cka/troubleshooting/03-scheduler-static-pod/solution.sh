#!/usr/bin/env bash
# Reference fix: correct the kubeconfig path in the scheduler static pod manifest. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
crictl ps -a --name kube-scheduler | head -3 || true
grep -n -- '--kubeconfig' /etc/kubernetes/manifests/kube-scheduler.yaml
ls /etc/kubernetes/*.conf
sed -i 's#- --kubeconfig=/etc/kubernetes/scheduler.config#- --kubeconfig=/etc/kubernetes/scheduler.conf#' /etc/kubernetes/manifests/kube-scheduler.yaml
EOF
echo "manifest fixed; the kubelet recreates the static pod within about 20 seconds"
