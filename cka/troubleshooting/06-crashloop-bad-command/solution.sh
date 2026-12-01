#!/usr/bin/env bash
# Reference fix: remove the step that fails (the missing config file read). Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-06

kc -n "$NS" logs deploy/worker --previous --tail=5 || true
kc -n "$NS" patch deploy worker --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","set -e; echo starting; while true; do echo working; sleep 10; done"]}]'
kc -n "$NS" rollout status deploy/worker --timeout=120s
