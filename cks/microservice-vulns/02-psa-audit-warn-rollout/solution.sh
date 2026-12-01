#!/usr/bin/env bash
# Reference solution for scenario 02. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-02

echo "Impact check before any change:"
kc label --dry-run=server --overwrite ns "$NS" pod-security.kubernetes.io/enforce=restricted || true

kc label ns "$NS" --overwrite \
  pod-security.kubernetes.io/enforce=baseline "pod-security.kubernetes.io/enforce-version=$PSA_VERSION" \
  pod-security.kubernetes.io/audit=restricted "pod-security.kubernetes.io/audit-version=$PSA_VERSION" \
  pod-security.kubernetes.io/warn=restricted "pod-security.kubernetes.io/warn-version=$PSA_VERSION"

kc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata: {name: legacy-agent, namespace: $NS}
spec:
  replicas: 1
  selector: {matchLabels: {app: legacy-agent}}
  template:
    metadata: {labels: {app: legacy-agent}}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
      - name: agent
        image: $BUSYBOX_IMAGE
        command: ["sh", "-c", "sleep 3600"]
        securityContext:
          allowPrivilegeEscalation: false
          capabilities: {drop: ["ALL"]}
EOF
kc -n "$NS" rollout status deploy/legacy-agent --timeout=120s
# The old ReplicaSet pod must be gone before the dry run is clean.
wait_for 60 bash -c "[ \$(kubectl --context '$KUBE_CONTEXT' -n $NS get pods -l app=legacy-agent --no-headers | wc -l) -eq 1 ]" || true

echo "Impact check after the fix:"
kc label --dry-run=server --overwrite ns "$NS" pod-security.kubernetes.io/enforce=restricted
kc label ns "$NS" --overwrite pod-security.kubernetes.io/enforce=restricted
