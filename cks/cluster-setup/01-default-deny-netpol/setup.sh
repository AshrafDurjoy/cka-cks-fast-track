#!/usr/bin/env bash
# Starting state: two apps and two clients in one namespace, no NetworkPolicy. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
NS=cks-cs-01

ensure_ns "$NS"
kc -n "$NS" create deployment web --image=nginx:1.27.3 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" create deployment api --image=nginx:1.27.3 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" expose deployment web --port=80 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" expose deployment api --port=80 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" apply -f - >/dev/null <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: frontend
  labels:
    role: frontend
spec:
  containers:
    - name: client
      image: busybox:1.36.1
      command: ["sleep", "36000"]
---
apiVersion: v1
kind: Pod
metadata:
  name: intruder
  labels:
    role: other
spec:
  containers:
    - name: client
      image: busybox:1.36.1
      command: ["sleep", "36000"]
YAML
kc -n "$NS" rollout status deployment/web --timeout=120s >/dev/null
kc -n "$NS" rollout status deployment/api --timeout=120s >/dev/null
kc -n "$NS" wait --for=condition=Ready pod/frontend pod/intruder --timeout=120s >/dev/null
echo "setup done: namespace $NS has web, api, frontend, intruder and no NetworkPolicy"
