#!/usr/bin/env bash
# Reference fix: replace the exiting command with a long-running loop. Status: not run.
# Capturing alert-fired.txt is your job; this only fixes the workload.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../lib/common.sh
source "$(dirname "$0")/../../lib/common.sh"
NS=obs-01

kc -n "$NS" logs deploy/flaky --previous --tail=5 || true
kc -n "$NS" patch deploy flaky --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","echo up; while true; do sleep 30; done"]}]'
kc -n "$NS" rollout status deploy/flaky --timeout=120s
