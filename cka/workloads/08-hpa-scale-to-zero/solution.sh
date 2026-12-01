#!/usr/bin/env bash
# Switch the HPA to the external queue_depth metric and allow zero replicas. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-08

kc -n "$NS" apply -f - <<'EOF'
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: worker
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: worker}
  minReplicas: 0
  maxReplicas: 5
  metrics:
    - type: External
      external:
        metric:
          name: queue_depth
          selector: {matchLabels: {queue: jobs}}
        target: {type: AverageValue, averageValue: "5"}
EOF
kc -n "$NS" get hpa worker -o wide
