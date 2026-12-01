#!/usr/bin/env bash
# Reference solution: key, CSR object, approval, Role and RoleBinding, kubeconfig. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-05
CTX="${KUBE_CONTEXT:-kind-cka}"
cd "$HERE"

openssl genrsa -out jane.key 2048
openssl req -new -key jane.key -subj "/CN=jane" -out jane.csr
kc apply -f - <<EOF
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: jane
spec:
  request: $(base64 < jane.csr | tr -d '\n')
  signerName: kubernetes.io/kube-apiserver-client
  expirationSeconds: 86400
  usages: ["client auth"]
EOF
kc certificate approve jane
kc get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt

kc -n "$NS" create role pod-reader --verb=get,list,watch --resource=pods
kc -n "$NS" create rolebinding jane-pod-reader --role=pod-reader --user=jane

server="$(kc config view --minify -o jsonpath='{.clusters[0].cluster.server}')"
kc config view --raw --minify -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > ca.pem
kubectl config --kubeconfig jane.kubeconfig set-cluster lab --server="$server" --certificate-authority=ca.pem --embed-certs=true
kubectl config --kubeconfig jane.kubeconfig set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true
kubectl config --kubeconfig jane.kubeconfig set-context jane --cluster=lab --user=jane --namespace="$NS"
kubectl config --kubeconfig jane.kubeconfig use-context jane
rm -f ca.pem jane.csr
echo "Context used: $CTX"
kubectl --kubeconfig jane.kubeconfig auth whoami
