#!/usr/bin/env bash
# Deployment api plus a Service with a wrong selector and a wrong targetPort. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-05

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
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
    spec:
      containers:
        - name: nginx
          image: nginx:1.27.3
          ports:
            - name: http
              containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api-server
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: v1
kind: Pod
metadata:
  name: client
  labels:
    app: client
spec:
  containers:
    - name: busybox
      image: busybox:1.36.1
      command: ["sleep", "infinity"]
EOF
kc -n "$NS" rollout status deploy/api --timeout=120s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Task: kubectl -n $NS exec client -- wget -qO- -T 3 http://api must return the nginx page."
