#!/usr/bin/env bash
# Reference solution: kubeadm upgrade of the control plane node. Status: not run.
# Package versions resolve at run time; apt-cache madison picks the newest patch (not checked).
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../../../labs/versions.env
source "$HERE/../../../labs/versions.env"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"
TO="$KUBEADM_UPGRADE_MINOR"

"$SSH" k8s-cp -- env TO="$TO" bash -s <<'EOF'
set -euo pipefail
sed -i "s#/v[0-9.]*/deb/#/v${TO}/deb/#" /etc/apt/sources.list.d/kubernetes.list
curl -fsSL "https://pkgs.k8s.io/core:/stable:/v${TO}/deb/Release.key" | gpg --dearmor --yes -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
apt-get update -q
PKG="$(apt-cache madison kubeadm | awk '{print $3}' | grep "^${TO}\." | sort -V | tail -1)"
echo "Upgrading to package $PKG"
apt-mark unhold kubeadm && apt-get install -y "kubeadm=${PKG}" && apt-mark hold kubeadm
kubeadm version -o short
kubeadm upgrade plan
kubeadm upgrade apply -y "v${PKG%%-*}"
EOF

kc drain k8s-cp --ignore-daemonsets --delete-emptydir-data

"$SSH" k8s-cp -- env TO="$TO" bash -s <<'EOF'
set -euo pipefail
PKG="$(apt-cache madison kubelet | awk '{print $3}' | grep "^${TO}\." | sort -V | tail -1)"
apt-mark unhold kubelet kubectl
apt-get install -y "kubelet=${PKG}" "kubectl=${PKG}"
apt-mark hold kubelet kubectl
systemctl daemon-reload
systemctl restart kubelet
EOF

kc uncordon k8s-cp
kc get nodes
