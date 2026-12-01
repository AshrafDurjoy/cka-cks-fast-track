#!/usr/bin/env bash
# Deployment api with no probes. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-02

ensure_ns "$NS"
kc -n "$NS" create deploy api --image=nginx:1.27.3 --replicas=2 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/api --timeout=120s
cat <<EOF
Task in $NS, Deployment api:
- readinessProbe: HTTP GET / on port 80
- livenessProbe: HTTP GET / on port 80, initialDelaySeconds 10, periodSeconds 15
EOF
