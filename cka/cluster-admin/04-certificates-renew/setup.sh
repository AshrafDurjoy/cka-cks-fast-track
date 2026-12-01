#!/usr/bin/env bash
# Records the current API server certificate start date, so verify can prove a renewal. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SSH="$HERE/../../../labs/kubeadm/ssh.sh"

"$SSH" k8s-cp -- bash -c 'openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -startdate | cut -d= -f2 > /root/cka-ca-04.before; rm -f /root/cert-expiry.txt; cat /root/cka-ca-04.before'
sleep 2
cat <<EOF
Task on k8s-cp:
1. Save the expiry report of every kubeadm certificate to /root/cert-expiry.txt.
2. Renew the API server certificate only.
3. Make the running API server use the new certificate.
EOF
