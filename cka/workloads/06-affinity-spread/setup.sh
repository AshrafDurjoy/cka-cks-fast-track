#!/usr/bin/env bash
# Deployment cache with 2 replicas and no affinity, so both may land on one node. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-06

ensure_ns "$NS"
kc -n "$NS" create deploy cache --image=nginx:1.27.3 --replicas=2 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/cache --timeout=120s
cat <<EOF
Task in $NS, Deployment cache:
- The 2 replicas must never share a node (required pod anti-affinity on kubernetes.io/hostname).
- Prefer nodes labelled tier=cache (preferred node affinity, weight 50). Label cka-worker tier=cache.
EOF
