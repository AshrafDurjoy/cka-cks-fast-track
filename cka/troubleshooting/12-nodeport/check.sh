#!/usr/bin/env bash
# Task: expose web on every node at port 30080.
[ "$(kubectl -n s12 get svc web -o jsonpath='{.spec.type}')" = "NodePort" ] || exit 1
[ "$(kubectl -n s12 get svc web -o jsonpath='{.spec.ports[0].nodePort}')" = "30080" ] || exit 1
kubectl -n s12 rollout status deploy/web --timeout=60s >/dev/null || exit 1
docker exec "${CLUSTER:-cka}-worker" curl -s -m 3 -o /dev/null localhost:30080
