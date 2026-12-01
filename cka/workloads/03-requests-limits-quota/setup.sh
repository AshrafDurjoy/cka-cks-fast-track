#!/usr/bin/env bash
# Namespace quota that needs requests and limits, and a Deployment with none, so no pods are created. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-03

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-quota
spec:
  hard:
    requests.cpu: 500m
    requests.memory: 256Mi
    limits.cpu: "1"
    limits.memory: 512Mi
    pods: "4"
EOF
kc -n "$NS" create deploy shop --image=nginx:1.27.3 --replicas=2 --dry-run=client -o yaml | kc -n "$NS" apply -f -
echo "Task: $NS/shop has 0 pods. Get 2 replicas running without changing team-quota."
