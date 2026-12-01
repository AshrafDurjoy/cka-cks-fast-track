#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-09
GATEWAY_API_VERSION=v1.2.1
NGF_VERSION=v1.6.1

kc apply -f "https://github.com/kubernetes-sigs/gateway-api/releases/download/${GATEWAY_API_VERSION}/standard-install.yaml"
kc apply -f "https://raw.githubusercontent.com/nginx/nginx-gateway-fabric/${NGF_VERSION}/deploy/crds.yaml"
kc apply -f "https://raw.githubusercontent.com/nginx/nginx-gateway-fabric/${NGF_VERSION}/deploy/default/deploy.yaml"
kc -n nginx-gateway rollout status deploy/nginx-gateway --timeout=300s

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
echo "Setup done. Create Gateway web-gw and HTTPRoute web-route."
