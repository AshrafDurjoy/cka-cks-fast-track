#!/usr/bin/env bash
kubectl create ns s02
kubectl -n s02 create deploy web --image=nginx:1.27 --replicas=2
kubectl -n s02 expose deploy web --port=80
kubectl -n s02 rollout status deploy/web --timeout=90s
kubectl -n s02 patch svc web -p '{"spec":{"selector":{"app":"wbe"}}}'
