#!/usr/bin/env bash
# Breaks node drains: a 3-replica web Deployment with one budget that allows no disruption (minAvailable 3) and a second
# budget on the same pods (overlap). Lab: kind-cka. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-adm-10
ensure_ns "$NS"
kc apply -n "$NS" -f - <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27-alpine
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-a
spec:
  minAvailable: 3
  selector:
    matchLabels:
      app: web
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-b
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app: web
YAML
kc -n "$NS" rollout status deploy/web --timeout=120s
echo "Budgets applied. Find which node holds a web pod, then run: kubectl drain <node> --ignore-daemonsets --timeout=30s"
echo "It should stall. Run pdb_check.py to see why, and fix the budgets (do not delete the Deployment)."
