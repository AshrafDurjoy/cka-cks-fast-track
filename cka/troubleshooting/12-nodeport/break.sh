#!/usr/bin/env bash
kubectl create ns s12
kubectl -n s12 create deploy web --image=nginx:1.27
kubectl -n s12 expose deploy web --port=80
