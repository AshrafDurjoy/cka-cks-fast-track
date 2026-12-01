#!/usr/bin/env bash
# Reference solution: requests and limits that fit 2 replicas inside the quota. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-03

kc -n "$NS" describe resourcequota team-quota
kc -n "$NS" set resources deploy/shop --requests=cpu=100m,memory=64Mi --limits=cpu=200m,memory=128Mi
kc -n "$NS" rollout status deploy/shop --timeout=120s
kc -n "$NS" describe resourcequota team-quota
