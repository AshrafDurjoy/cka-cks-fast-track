#!/usr/bin/env bash
kubectl create ns s15
kubectl -n s15 apply -f - <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: model
spec:
  replicas: 1
  selector:
    matchLabels:
      app: model
  template:
    metadata:
      labels:
        app: model
    spec:
      nodeSelector:
        accelerator: gpu
      tolerations:
        - key: accelerator
          operator: Equal
          value: gpu
          effect: NoSchedule
      containers:
        - name: model
          image: nginx:1.27
YAML
