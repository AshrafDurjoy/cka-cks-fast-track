#!/usr/bin/env bash
# Starting state: a workload with open egress and an in-cluster service it needs. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
NS=cks-cs-02

ensure_ns "$NS"
kc -n "$NS" create deployment catalog --image=nginx:1.27.3 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" expose deployment catalog --port=80 --dry-run=client -o yaml | kc apply -f - >/dev/null
kc -n "$NS" apply -f - >/dev/null <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: workload
  labels:
    app: workload
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sleep", "36000"]
YAML
kc -n "$NS" rollout status deployment/catalog --timeout=120s >/dev/null
kc -n "$NS" wait --for=condition=Ready pod/workload --timeout=120s >/dev/null
echo "setup done: $NS/workload has unrestricted egress, including to 169.254.169.254"
