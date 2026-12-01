#!/usr/bin/env bash
kubectl create ns s04
kubectl -n s04 create deploy web --image=nginx:1.27
kubectl -n s04 rollout status deploy/web --timeout=90s
kubectl -n s04 patch deploy web --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/command","value":["nginx-wrong"]}]'
