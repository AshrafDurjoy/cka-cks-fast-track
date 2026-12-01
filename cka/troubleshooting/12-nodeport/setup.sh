#!/usr/bin/env bash
# Healthy pods, NodePort Service with protocol UDP, so HTTP over TCP never reaches nginx. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-12

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27.3
          ports:
            - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  type: NodePort
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30812
      protocol: UDP
---
apiVersion: v1
kind: Pod
metadata:
  name: client
spec:
  containers:
    - name: busybox
      image: busybox:1.36.1
      command: ["sleep", "infinity"]
EOF
kc -n "$NS" rollout status deploy/web --timeout=120s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Task: http://web (and node port 30812) must serve the nginx page. Fix the Service."
