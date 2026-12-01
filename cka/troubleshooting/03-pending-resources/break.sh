#!/usr/bin/env bash
kubectl create ns s03
kubectl -n s03 create deploy web --image=nginx:1.27
kubectl -n s03 rollout status deploy/web --timeout=90s
kubectl -n s03 set resources deploy/web --requests=cpu=100
