#!/usr/bin/env bash
# Creates the tenant namespace with open networking and an intruder in another namespace. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-05
OTHER=cks-mv-05-other

ensure_ns "$NS"
ensure_ns "$OTHER"
kc apply -f - <<EOF
apiVersion: v1
kind: Pod
metadata: {name: web, namespace: $NS, labels: {app: web}}
spec:
  containers:
  - name: web
    image: $BUSYBOX_IMAGE
    command: ["sh", "-c", "mkdir -p /www && echo team-a-ok > /www/index.html && httpd -f -p 8080 -h /www"]
    resources: {requests: {cpu: 50m, memory: 32Mi}, limits: {cpu: 100m, memory: 64Mi}}
---
apiVersion: v1
kind: Service
metadata: {name: web, namespace: $NS}
spec:
  selector: {app: web}
  ports: [{port: 8080, targetPort: 8080}]
---
apiVersion: v1
kind: Pod
metadata: {name: tenant-client, namespace: $NS}
spec:
  containers:
  - name: c
    image: $BUSYBOX_IMAGE
    command: ["sh", "-c", "sleep 3600"]
    resources: {requests: {cpu: 50m, memory: 32Mi}, limits: {cpu: 100m, memory: 64Mi}}
---
apiVersion: v1
kind: Pod
metadata: {name: intruder, namespace: $OTHER}
spec:
  containers:
  - name: c
    image: $BUSYBOX_IMAGE
    command: ["sh", "-c", "sleep 3600"]
EOF
kc -n "$NS" wait --for=condition=Ready pod/web pod/tenant-client --timeout=120s
kc -n "$OTHER" wait --for=condition=Ready pod/intruder --timeout=120s
echo "Setup done. intruder in $OTHER can reach web.$NS:8080."
