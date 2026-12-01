#!/usr/bin/env bash
# Reference solution: report, renew one cert, restart the static pod by moving its manifest out and back. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -s <<'EOF'
set -euo pipefail
kubeadm certs check-expiration | tee /root/cert-expiry.txt
kubeadm certs renew apiserver
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -dates
mv /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml
sleep 20
mv /root/kube-apiserver.yaml /etc/kubernetes/manifests/kube-apiserver.yaml
EOF
