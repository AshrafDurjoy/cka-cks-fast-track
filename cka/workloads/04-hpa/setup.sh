#!/usr/bin/env bash
# Deployment cpu-app with a CPU request and no autoscaler. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-04

ensure_ns "$NS"
kc -n "$NS" create deploy cpu-app --image=nginx:1.27.3 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" set resources deploy/cpu-app --requests=cpu=100m,memory=64Mi --limits=cpu=200m,memory=128Mi
kc -n "$NS" rollout status deploy/cpu-app --timeout=120s
echo "Task: autoscale $NS/cpu-app between 1 and 5 replicas at 50% average CPU utilization (HPA named cpu-app)."
