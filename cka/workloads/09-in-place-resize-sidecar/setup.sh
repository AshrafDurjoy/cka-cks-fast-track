#!/usr/bin/env bash
# An app with a native sidecar (restartable init container) that is starved at 50m CPU and falling behind.
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-09
HERE="$(cd "$(dirname "$0")" && pwd)"

ensure_ns "$NS"
kc -n "$NS" apply -f - >/dev/null <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: app
  labels: {app: web}
spec:
  initContainers:
    - name: log-shipper
      image: busybox:1.36.1
      restartPolicy: Always          # native sidecar
      command: ["sh", "-c", "while true; do md5sum /dev/zero | head -c 1 >/dev/null; sleep 1; done"]
      resizePolicy:
        - {resourceName: cpu, restartPolicy: NotRequired}
      resources:
        requests: {cpu: 50m, memory: 32Mi}
        limits: {cpu: 50m, memory: 32Mi}
  containers:
    - name: web
      image: nginx:1.27.3
      resources:
        requests: {cpu: 100m, memory: 64Mi}
        limits: {cpu: 100m, memory: 64Mi}
EOF
kc -n "$NS" wait --for=condition=Ready pod/app --timeout=90s >/dev/null
kc -n "$NS" get pod app -o jsonpath='{.metadata.uid}' > "$HERE/.uid"
echo "Task: the log-shipper sidecar is throttled at 50m CPU. Give it 200m (requests and limits) without restarting or recreating the pod."
