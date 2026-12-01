#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-05

for ns in "$NS" "$NS-frontend" "$NS-other"; do ensure_ns "$ns"; done
kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 1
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
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
YAML
for ns in "$NS" "$NS-frontend" "$NS-other"; do
  name=client
  [[ "$ns" == "$NS" ]] && name=insider
  kc -n "$ns" apply -f - <<YAML
apiVersion: v1
kind: Pod
metadata:
  name: ${name}
  labels:
    app: ${name}
spec:
  containers:
    - name: curl
      image: curlimages/curl:8.11.1
      command: ["sleep", "86400"]
YAML
done
kc -n "$NS" rollout status deploy/web --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/insider --timeout=120s
kc -n "$NS-frontend" wait --for=condition=Ready pod/client --timeout=120s
kc -n "$NS-other" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Lock down cka-net-05."
