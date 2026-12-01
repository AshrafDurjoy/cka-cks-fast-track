#!/usr/bin/env bash
kubectl create ns s13
kubectl -n s13 create deploy web --image=nginx:1.27
kubectl -n s13 expose deploy web --port=80
kubectl -n s13 rollout status deploy/web --timeout=90s
kubectl -n s13 apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-egress
spec:
  podSelector: {}
  policyTypes: ["Egress"]
YAML
