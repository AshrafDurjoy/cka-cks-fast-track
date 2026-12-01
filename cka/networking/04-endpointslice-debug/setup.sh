#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-04

ensure_ns "$NS"
kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
        tier: backend
    spec:
      containers:
        - name: echo
          image: hashicorp/http-echo:1.0.0
          args: ["-text=api-ok", "-listen=:5678"]
          ports:
            - containerPort: 5678
---
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api-v2
  ports:
    - port: 80
      targetPort: 8080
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
kc -n "$NS" rollout status deploy/api --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Service api is broken. Fix the Service only."
