#!/usr/bin/env bash
kubectl create ns s08 >/dev/null 2>&1 || true
kubectl -n s08 run "dns-$RANDOM" --rm -i --restart=Never --image=busybox:1.36 -- nslookup -timeout=3 kubernetes.default.svc.cluster.local >/dev/null
