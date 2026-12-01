#!/usr/bin/env bash
kubectl create ns s06
kubectl -n s06 create deploy web --image=nginx:1.27
kubectl -n s06 expose deploy web --port=80
kubectl -n s06 rollout status deploy/web --timeout=90s
kubectl -n s06 apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes: ["Ingress"]
YAML
