#!/usr/bin/env bash
# An app whose service account is bound to cluster-admin and auto-mounts its token. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-ch-01

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: ServiceAccount
metadata:
  name: app
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: app
  template:
    metadata:
      labels:
        app: app
    spec:
      serviceAccountName: app
      containers:
        - name: app
          image: busybox:1.36.1
          command: ["sleep", "infinity"]
EOF
kc create clusterrolebinding cks-ch-01-app-admin --clusterrole=cluster-admin --serviceaccount="$NS:app" \
  --dry-run=client -o yaml | kc apply -f -
kc -n "$NS" rollout status deploy/app --timeout=120s
echo "Task: the app never calls the Kubernetes API. Remove its excess power and stop its token being mounted."
