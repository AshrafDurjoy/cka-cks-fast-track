#!/usr/bin/env bash
# Task 1: attach an ephemeral container to nosh and read its IP. Task 2: recreate crashy with the mount path its command expects.
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-16

kc -n "$NS" debug nosh -c dbg --image=busybox:1.36.1 --target=pause -- sleep 3600
wait_for 60 kc -n "$NS" exec nosh -c dbg -- true
kc -n "$NS" exec nosh -c dbg -- hostname -i > "$(dirname "$0")/answer.txt"

kc -n "$NS" delete pod crashy --wait=true
kc apply -n "$NS" -f - <<'YAML'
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
          mountPath: /config
  volumes:
    - name: cfg
      configMap:
        name: app-config
YAML
kc -n "$NS" wait --for=condition=Ready pod/crashy --timeout=90s
