#!/usr/bin/env bash
kubectl -n kube-system scale deploy coredns --replicas=0
kubectl -n kube-system wait --for=delete pod -l k8s-app=kube-dns --timeout=60s
