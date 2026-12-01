#!/usr/bin/env bash
# PVC that asks for a StorageClass that does not exist, plus a pod that mounts it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-14

ensure_ns "$NS"
kc apply -n "$NS" -f "$(dirname "$0")/app.yaml"
echo "Task: pod $NS/app is Pending. Make it Running with its data volume. You may recreate objects."
