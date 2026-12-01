#!/usr/bin/env bash
# Reference solution for scenario 04. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-04

kc apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: app-secret-reader, namespace: $NS}
rules:
- apiGroups: [""]
  resources: ["secrets"]
  resourceNames: ["api-key"]
  verbs: ["get"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: app-secret-reader, namespace: $NS}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: app-secret-reader}
subjects:
- {kind: ServiceAccount, name: app, namespace: $NS}
EOF
kc -n "$NS" delete rolebinding app-secrets-admin --ignore-not-found
kc -n "$NS" delete role app-secrets-admin --ignore-not-found

kc apply -f - <<EOF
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
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
      - name: app
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
        volumeMounts:
        - name: api-key
          mountPath: /etc/app
          readOnly: true
        securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: ["ALL"]}}
      volumes:
      - name: api-key
        secret:
          secretName: api-key
          defaultMode: 0440
          items:
          - {key: key, path: api-key}
EOF
kc -n "$NS" rollout status deploy/app --timeout=120s
