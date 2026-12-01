#!/usr/bin/env bash
kubectl create ns s01
kubectl -n s01 create deploy web --image=nginx:1.99.99-does-not-exist --replicas=2
