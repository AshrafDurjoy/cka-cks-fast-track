#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-08
INGRESS_NGINX_VERSION=controller-v1.12.1
WORK="$(cd "$(dirname "$0")" && pwd)/.work"

kc apply -f "https://raw.githubusercontent.com/kubernetes/ingress-nginx/${INGRESS_NGINX_VERSION}/deploy/static/provider/kind/deploy.yaml"
kc -n ingress-nginx wait --for=condition=Complete job --all --timeout=180s || true
kc -n ingress-nginx rollout status deploy/ingress-nginx-controller --timeout=300s

mkdir -p "$WORK"
if [[ ! -s "$WORK/tls.crt" ]]; then
  openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
    -keyout "$WORK/tls.key" -out "$WORK/tls.crt" \
    -subj "/CN=secure.acme.local" -addext "subjectAltName=DNS:secure.acme.local"
fi

ensure_ns "$NS"
kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: secure
spec:
  replicas: 1
  selector:
    matchLabels:
      app: secure
  template:
    metadata:
      labels:
        app: secure
    spec:
      containers:
        - name: echo
          image: hashicorp/http-echo:1.0.0
          args: ["-text=secure-ok", "-listen=:5678"]
          ports:
            - containerPort: 5678
---
apiVersion: v1
kind: Service
metadata:
  name: secure
spec:
  selector:
    app: secure
  ports:
    - port: 80
      targetPort: 5678
---
apiVersion: v1
kind: Pod
metadata:
  name: client
spec:
  containers:
    - name: curl
      image: curlimages/curl:8.11.1
      command: ["sleep", "86400"]
YAML
kc -n "$NS" rollout status deploy/secure --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Cert and key are in $WORK."
