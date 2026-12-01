#!/usr/bin/env bash
# Reference fix: point the readinessProbe at the port nginx listens on. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-09

kc -n "$NS" patch deploy web --type=json \
  -p '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/port","value":80}]'
kc -n "$NS" rollout status deploy/web --timeout=120s
