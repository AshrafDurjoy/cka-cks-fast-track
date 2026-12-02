#!/usr/bin/env bash
# Recreate grower with a 256Mi limit. A pod's resources cannot be edited in place, so it is deleted and applied again.
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-07
kc -n "$NS" delete pod grower --ignore-not-found --wait=true
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: grower
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sh", "-c", "x=$(head -c 60000000 /dev/zero | tr '\\0' x); echo holding ${#x} bytes; sleep 3600"]
      resources:
        requests: {memory: 32Mi}
        limits: {memory: 256Mi}
EOF
kc -n "$NS" wait --for=condition=Ready pod/grower --timeout=120s
