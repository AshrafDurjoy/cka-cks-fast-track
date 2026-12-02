#!/usr/bin/env bash
# Create a Workload with a gang policy (minCount 3) and recreate the pods pointing at it.
# FIELD NAMES NOT CHECKED: written from the v1.35 alpha shape (scheduling.k8s.io Workload with
# spec.podGroups[].policy.gang.minCount, pod spec.workloadRef). v1.37 moved this to Beta and the docs
# now list separate PodGroup and CompositePodGroup APIs, so run `kubectl explain workload.spec` and
# `kubectl explain pod.spec.workloadRef` on your v1.37 cluster and adjust before trusting this.
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-07
VERSION="$(kc api-resources --api-group=scheduling.k8s.io -o wide | awk '/^workloads /{print $3}')"
VERSION="${VERSION:-scheduling.k8s.io/v1beta1}"

kc -n "$NS" delete pods -l app=train --wait=true
kc -n "$NS" apply -f - <<EOF
apiVersion: ${VERSION}
kind: Workload
metadata:
  name: training
spec:
  podGroups:
    - name: workers
      policy:
        gang:
          minCount: 3
EOF
for i in 0 1 2; do
  kc -n "$NS" apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata:
  name: train-$i
  labels: {app: train, team: platform, cost-centre: ai-lab}
spec:
  workloadRef:
    name: training
    podGroup: workers
  nodeSelector: {accelerator: gpu}
  containers:
    - name: train
      image: busybox:1.36.1
      command: ["sleep", "3600"]
      resources:
        limits: {nvidia.com/gpu: 4}
EOF
done
kc -n "$NS" get pods -o wide
