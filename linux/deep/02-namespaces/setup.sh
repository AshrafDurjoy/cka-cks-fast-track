#!/usr/bin/env bash
# A two-container pod. They share the network namespace but not the PID namespace. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-02

ensure_ns "$NS"
kc apply -n "$NS" -f "$(dirname "$0")/pod.yaml"
kc -n "$NS" wait --for=condition=Ready pod/pair --timeout=60s >/dev/null
echo "Task: the sidecar must see the app's processes (for a debugger or a log shipper). Change the pod so it can."
