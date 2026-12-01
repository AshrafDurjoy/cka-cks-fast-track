#!/usr/bin/env bash
# Creates cks-mv-04 with a Secret in env and an over-broad Role. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-04

ensure_ns "$NS"
kc -n "$NS" create secret generic api-key --from-literal=key=demo-api-key-not-real --dry-run=client -o yaml | kc apply -f -
kc -n "$NS" create secret generic payroll-db --from-literal=password=demo-payroll-not-real --dry-run=client -o yaml | kc apply -f -
kc -n "$NS" delete role app-secret-reader --ignore-not-found >/dev/null
kc -n "$NS" delete rolebinding app-secret-reader --ignore-not-found >/dev/null
kc apply -f - <<EOF
apiVersion: v1
kind: ServiceAccount
metadata: {name: app, namespace: $NS}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: app-secrets-admin, namespace: $NS}
rules:
- apiGroups: [""]
  resources: ["secrets"]
  verbs: ["*"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: app-secrets-admin, namespace: $NS}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: app-secrets-admin}
subjects:
- {kind: ServiceAccount, name: app, namespace: $NS}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: app, namespace: $NS}
spec:
  replicas: 1
  selector: {matchLabels: {app: app}}
  template:
    metadata: {labels: {app: app}}
    spec:
      serviceAccountName: app
      securityContext: {runAsNonRoot: true, runAsUser: 10001, seccompProfile: {type: RuntimeDefault}}
      containers:
      - name: app
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
        env:
        - name: API_KEY
          valueFrom:
            secretKeyRef: {name: api-key, key: key}
        securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: ["ALL"]}}
EOF
kc -n "$NS" rollout status deploy/app --timeout=120s
echo "Setup done."
