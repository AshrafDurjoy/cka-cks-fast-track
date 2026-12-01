#!/usr/bin/env bash
# Single-container nginx pod; the task adds a shared emptyDir and a sidecar. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-03

ensure_ns "$NS"
kc apply -n "$NS" -f "$(dirname "$0")/web.yaml"
kc -n "$NS" wait --for=condition=Ready pod/web --timeout=120s
cat <<EOF
Task: recreate pod $NS/web (start from web.yaml in this folder) so that:
- nginx (container app) writes its logs to /var/log/nginx on an emptyDir volume named logs
- a second container log-shipper (busybox:1.36.1) mounts the same volume and runs
  tail -n+1 -F /var/log/nginx/access.log
EOF
