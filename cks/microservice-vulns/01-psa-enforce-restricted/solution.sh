#!/usr/bin/env bash
# Reference solution for scenario 01. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-01

kc label ns "$NS" --overwrite \
  pod-security.kubernetes.io/enforce=restricted \
  "pod-security.kubernetes.io/enforce-version=$PSA_VERSION"

kc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: $NS
spec:
  replicas: 2
  selector:
    matchLabels: {app: web}
  template:
    metadata:
      labels: {app: web}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
      - name: web
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
        securityContext:
          allowPrivilegeEscalation: false
          capabilities:
            drop: ["ALL"]
EOF
kc -n "$NS" rollout status deploy/web --timeout=120s
