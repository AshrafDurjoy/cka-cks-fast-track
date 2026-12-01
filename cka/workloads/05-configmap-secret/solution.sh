#!/usr/bin/env bash
# Reference solution: imperative ConfigMap and Secret, declarative pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-05

kc -n "$NS" create configmap app-config --from-literal=mode=prod
kc -n "$NS" create secret generic db-creds --from-literal=password=changeme-demo
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: app
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sleep", "infinity"]
      env:
        - name: APP_MODE
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: mode
      volumeMounts:
        - name: creds
          mountPath: /etc/app/creds
          readOnly: true
  volumes:
    - name: creds
      secret:
        secretName: db-creds
EOF
kc -n "$NS" wait --for=condition=Ready pod/app --timeout=120s
