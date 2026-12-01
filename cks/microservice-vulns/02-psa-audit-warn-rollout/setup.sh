#!/usr/bin/env bash
# Creates cks-mv-02 with one compliant and one non-compliant Deployment. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-02

ensure_ns "$NS"
kc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata: {name: frontend, namespace: $NS}
spec:
  replicas: 1
  selector: {matchLabels: {app: frontend}}
  template:
    metadata: {labels: {app: frontend}}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
      - name: frontend
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
        securityContext:
          allowPrivilegeEscalation: false
          capabilities: {drop: ["ALL"]}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: legacy-agent, namespace: $NS}
spec:
  replicas: 1
  selector: {matchLabels: {app: legacy-agent}}
  template:
    metadata: {labels: {app: legacy-agent}}
    spec:
      containers:
      - name: agent
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
EOF
kc -n "$NS" rollout status deploy/frontend --timeout=120s
kc -n "$NS" rollout status deploy/legacy-agent --timeout=120s
echo "Setup done. No PSA labels on $NS yet."
