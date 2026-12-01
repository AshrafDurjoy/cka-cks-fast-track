#!/usr/bin/env bash
kubectl create ns s11
kubectl -n s11 create deploy web --image=nginx:1.27 --replicas=2
kubectl -n s11 rollout status deploy/web --timeout=90s
kubectl -n s11 create service clusterip web --tcp=80:8080
