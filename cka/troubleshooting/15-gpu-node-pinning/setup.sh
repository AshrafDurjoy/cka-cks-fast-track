#!/usr/bin/env bash
# Model Deployment that needs a GPU node label and toleration; no node has them yet. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-15
GPU_NODE="${GPU_NODE:-cka-worker2}"

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: model
spec:
  replicas: 1
  selector:
    matchLabels:
      app: model
  template:
    metadata:
      labels:
        app: model
    spec:
      nodeSelector:
        accelerator: gpu
      tolerations:
        - key: accelerator
          operator: Equal
          value: gpu
          effect: NoSchedule
      containers:
        - name: model
          image: nginx:1.27.3
EOF
echo "Task: $GPU_NODE plays the GPU node. Make model run there, and only model-style pods (with the toleration) may run there."
