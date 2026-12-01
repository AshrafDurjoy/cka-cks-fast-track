#!/usr/bin/env bash
# Namespace with one pod; the task creates user jane with a client certificate and a Role. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-05

ensure_ns "$NS"
kc -n "$NS" run sample --image=nginx:1.27.3 --dry-run=client -o yaml | kc -n "$NS" apply -f -
cat <<EOF
Task:
1. Make a private key and CSR for user jane (CN=jane) with openssl, in this folder (git ignores *.key).
2. Create CertificateSigningRequest jane (signer kubernetes.io/kube-apiserver-client, usage client auth), approve it, save the cert.
3. Give jane get, list and watch on pods in $NS only.
4. Write a kubeconfig for jane to $HERE/jane.kubeconfig (git ignores *.kubeconfig).
EOF
