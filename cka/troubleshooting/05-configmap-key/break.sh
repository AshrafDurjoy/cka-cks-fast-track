#!/usr/bin/env bash
kubectl create ns s05
kubectl -n s05 create configmap app-config --from-literal=MODE=prod
kubectl -n s05 apply -f - <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: app
spec:
  containers:
    - name: app
      image: nginx:1.27
      env:
        - name: APP_MODE
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: mode
YAML
