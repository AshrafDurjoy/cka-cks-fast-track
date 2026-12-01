#!/usr/bin/env bash
# Client pod, then CoreDNS scaled to zero so every lookup fails. Cluster scope. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-08

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: client
spec:
  containers:
    - name: busybox
      image: busybox:1.36.1
      command: ["sleep", "infinity"]
EOF
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
kc -n kube-system scale deploy coredns --replicas=0
kc -n kube-system wait --for=delete pod -l k8s-app=kube-dns --timeout=90s || true
echo "Task: pods in $NS cannot resolve service names. Restore cluster DNS."
