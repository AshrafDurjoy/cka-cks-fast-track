#!/usr/bin/env bash
N="${CLUSTER:-cka}-worker2"
kubectl -n s15 rollout status deploy/model --timeout="${CHECK_TIMEOUT:-60}s" || exit 1
# The model pod must run on the GPU node only.
[ "$(kubectl -n s15 get pod -l app=model -o jsonpath='{.items[0].spec.nodeName}')" = "$N" ] || exit 1
# And the GPU node must repel normal pods.
kubectl get node "$N" -o jsonpath='{.spec.taints[*].key}' | grep -q accelerator
