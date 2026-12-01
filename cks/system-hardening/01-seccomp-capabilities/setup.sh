#!/usr/bin/env bash
# A privileged worker with no seccomp profile. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sh-01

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
          command: ["sh", "-c", "while true; do date; sleep 30; done"]
          securityContext:
            privileged: true
EOF
kc -n "$NS" rollout status deploy/worker --timeout=120s
echo "Task: worker only prints the date. Run it under the RuntimeDefault seccomp profile with no privileges or capabilities."
