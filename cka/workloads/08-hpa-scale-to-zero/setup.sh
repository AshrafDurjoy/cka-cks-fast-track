#!/usr/bin/env bash
# The queue is empty but the worker HPA keeps 1 replica running all night, on a metric that cannot
# scale to zero. Needs kube-prometheus-stack and prometheus-adapter with adapter-values.yaml. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-08
HERE="$(cd "$(dirname "$0")" && pwd)"

ensure_ns "$NS"
kc -n "$NS" apply -f "$HERE/queue.yaml" >/dev/null
kc -n "$NS" apply -f - >/dev/null <<'EOF'
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: worker
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: worker}
  minReplicas: 1
  maxReplicas: 5
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: {type: Utilization, averageUtilization: 50}
EOF
echo "Task: the jobs queue is empty most of the day. Make worker scale to zero when queue_depth is 0 and come back when work arrives."
