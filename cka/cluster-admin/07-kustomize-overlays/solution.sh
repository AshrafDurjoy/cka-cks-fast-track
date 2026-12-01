#!/usr/bin/env bash
# Reference solution: write the prod overlay into work/ and apply it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
OVERLAY="$HERE/work/overlays/prod"
mkdir -p "$OVERLAY"

cat > "$OVERLAY/kustomization.yaml" <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: cka-ca-07
namePrefix: prod-
resources:
  - ../../../base
replicas:
  - name: web
    count: 3
labels:
  - pairs:
      env: prod
patches:
  - path: memory.yaml
EOF
cat > "$OVERLAY/memory.yaml" <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  template:
    spec:
      containers:
        - name: web
          resources:
            requests:
              memory: 128Mi
EOF
kc kustomize "$OVERLAY"
kc apply -k "$OVERLAY"
kc -n cka-ca-07 rollout status deploy/prod-web --timeout=120s
