#!/usr/bin/env bash
# A pod with a 128Mi memory limit and a 250m CPU limit. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-01

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: capped
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sleep", "3600"]
      resources:
        requests: {cpu: 100m, memory: 64Mi}
        limits: {cpu: 250m, memory: 128Mi}
EOF
kc -n "$NS" wait --for=condition=Ready pod/capped --timeout=60s >/dev/null
echo "Task: find what the kernel enforces for pod capped. Write memory.max (line 1) and cpu.max (line 2) to $(dirname "$0")/answer.txt"
