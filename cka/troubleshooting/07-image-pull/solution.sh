#!/usr/bin/env bash
# Reference fix: roll back to the last good ReplicaSet. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-07

kc -n "$NS" rollout history deploy/shop
kc -n "$NS" rollout undo deploy/shop
kc -n "$NS" rollout status deploy/shop --timeout=120s
