#!/usr/bin/env bash
# Reference solution: strategy, update, rollback. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-01

kc -n "$NS" patch deploy web -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
kc -n "$NS" set image deploy/web nginx=nginx:1.27.4
kc -n "$NS" rollout status deploy/web --timeout=180s
kc -n "$NS" rollout history deploy/web
kc -n "$NS" rollout undo deploy/web
kc -n "$NS" rollout status deploy/web --timeout=180s
