#!/usr/bin/env bash
# Deployment web on nginx:1.27.3 with the default rolling update strategy. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-01

ensure_ns "$NS"
kc -n "$NS" create deploy web --image=nginx:1.27.3 --replicas=4 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/web --timeout=120s
cat <<EOF
Task in $NS:
1. Set the strategy so a rollout never drops below 4 ready pods: maxSurge 1, maxUnavailable 0.
2. Update web to nginx:1.27.4 and wait for the rollout.
3. Roll back to the previous revision.
EOF
