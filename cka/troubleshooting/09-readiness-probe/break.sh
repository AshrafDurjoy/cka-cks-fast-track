#!/usr/bin/env bash
kubectl create ns s09
kubectl -n s09 create deploy web --image=nginx:1.27 --replicas=2
kubectl -n s09 rollout status deploy/web --timeout=90s
kubectl -n s09 patch deploy web --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/readinessProbe","value":{"httpGet":{"path":"/","port":8081},"periodSeconds":3}}]'
