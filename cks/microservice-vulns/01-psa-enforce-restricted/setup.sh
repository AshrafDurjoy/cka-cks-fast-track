#!/usr/bin/env bash
# Creates namespace cks-mv-01 with a non-compliant Deployment. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-01

ensure_ns "$NS"
kc label ns "$NS" --overwrite \
  pod-security.kubernetes.io/enforce- pod-security.kubernetes.io/enforce-version- >/dev/null 2>&1 || true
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
      containers:
      - name: web
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
EOF
kc -n "$NS" rollout status deploy/web --timeout=120s
echo "Setup done. Namespace $NS has no PSA labels and web runs as root."
