#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-07
INGRESS_NGINX_VERSION=controller-v1.12.1

kc apply -f "https://raw.githubusercontent.com/kubernetes/ingress-nginx/${INGRESS_NGINX_VERSION}/deploy/static/provider/kind/deploy.yaml"
kc -n ingress-nginx wait --for=condition=Complete job --all --timeout=180s || true
kc -n ingress-nginx rollout status deploy/ingress-nginx-controller --timeout=300s

ensure_ns "$NS"
for app in alpha beta; do
  kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${app}
spec:
  replicas: 1
  selector:
    matchLabels:
      app: ${app}
  template:
    metadata:
      labels:
        app: ${app}
    spec:
      containers:
        - name: echo
          image: hashicorp/http-echo:1.0.0
          args: ["-text=${app}-ok", "-listen=:5678"]
          ports:
            - containerPort: 5678
---
apiVersion: v1
kind: Service
metadata:
  name: ${app}
spec:
  selector:
    app: ${app}
  ports:
    - port: 80
      targetPort: 5678
YAML
  kc -n "$NS" rollout status "deploy/${app}" --timeout=180s
done
kc -n "$NS" apply -f - <<YAML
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
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Create Ingress shop."
