#!/usr/bin/env bash
# Two broken pods for kubectl debug. Lab: kind-cka. Status: not run.
#   nosh:   a pod whose image has no shell (the pause image). kubectl exec cannot help. Find its IP as seen from inside its network
#           namespace with an ephemeral container and write it to answer.txt.
#   crashy: a pod in CrashLoopBackOff because its config file is not where the command looks. Find out why with logs and a pod copy,
#           then fix it.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-16

ensure_ns "$NS"
rm -f "$(dirname "$0")/answer.txt"
kc apply -n "$NS" -f - <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: nosh
spec:
  containers:
    - name: pause
      image: registry.k8s.io/pause:3.9
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  app.conf: |
    mode=production
---
apiVersion: v1
kind: Pod
metadata:
  name: crashy
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sh", "-c", "cat /config/app.conf && sleep 3600"]
      volumeMounts:
        - name: cfg
          mountPath: /cfg
  volumes:
    - name: cfg
      configMap:
        name: app-config
YAML
kc -n "$NS" wait --for=condition=Ready pod/nosh --timeout=90s >/dev/null
echo "nosh is running without a shell. crashy will go into CrashLoopBackOff in about a minute."
echo "Task 1: write nosh's IP, read from inside its network namespace with an ephemeral container, into $(dirname "$0")/answer.txt"
echo "Task 2: find why crashy crashes (logs, then a debug copy) and fix it."
