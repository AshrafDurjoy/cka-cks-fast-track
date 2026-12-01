#!/usr/bin/env bash
# Worker Deployment whose command exits at once, so it loops in CrashLoopBackOff. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-06

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: worker
spec:
  replicas: 1
  selector:
    matchLabels:
      app: worker
  template:
    metadata:
      labels:
        app: worker
    spec:
      containers:
        - name: worker
          image: busybox:1.36.1
          command: ["sh", "-c", "set -e; echo starting; cat /config/worker.conf; while true; do echo working; sleep 10; done"]
EOF
echo "Task: $NS/worker keeps restarting. It must print 'working' every 10 seconds. Fix the Deployment."
