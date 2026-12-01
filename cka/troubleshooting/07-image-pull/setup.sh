#!/usr/bin/env bash
# Healthy shop Deployment, then an update to an image tag that does not exist. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-07

ensure_ns "$NS"
kc -n "$NS" create deploy shop --image=nginx:1.27.3 --replicas=3 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/shop --timeout=120s
kc -n "$NS" set image deploy/shop nginx=nginx:1.27.99-doesnotexist
echo "Task: the latest $NS/shop release is stuck. Get all 3 replicas Ready on a real nginx 1.27 tag."
