#!/usr/bin/env bash
# Healthy web Deployment, then an update with a readinessProbe on the wrong port. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-09

ensure_ns "$NS"
kc -n "$NS" create deploy web --image=nginx:1.27.3 --replicas=2 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/web --timeout=120s
kc -n "$NS" patch deploy web --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/readinessProbe","value":{"httpGet":{"path":"/","port":8081},"periodSeconds":3,"failureThreshold":2}}]'
echo "Task: the latest rollout of $NS/web never finishes. Make it finish without removing the probe."
