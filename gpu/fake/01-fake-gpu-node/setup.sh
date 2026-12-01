#!/usr/bin/env bash
# Three trainer pods that each ask for one nvidia.com/gpu. No node has any, so they stay Pending. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=gpu-fake-01
GPU_NODE="${GPU_NODE:-cka-worker2}"

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: trainer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: trainer
  template:
    metadata:
      labels:
        app: trainer
    spec:
      nodeSelector:
        accelerator: gpu
      containers:
        - name: trainer
          image: busybox:1.36.1
          command: ["sh", "-c", "echo pretend GPU work; sleep 3600"]
          resources:
            limits:
              nvidia.com/gpu: 1
EOF
echo "Task: $GPU_NODE has no GPU. Make it look like a node with 4 GPUs (label accelerator=gpu) so all 3 trainer pods run there."
