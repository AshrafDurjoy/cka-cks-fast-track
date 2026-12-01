#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-02

ensure_ns "$NS"
kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: echo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: echo
  template:
    metadata:
      labels:
        app: echo
    spec:
      containers:
        - name: echo
          image: hashicorp/http-echo:1.0.0
          args: ["-text=nodeport-ok", "-listen=:5678"]
          ports:
            - containerPort: 5678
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
kc -n "$NS" rollout status deploy/echo --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Create NodePort service echo-np on 30080."
