#!/usr/bin/env bash
# shareProcessNamespace is immutable, so the pod is recreated. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-02

kc -n "$NS" delete pod pair --wait=true
# awk, not sed: macOS sed cannot insert a newline in a replacement.
awk '{print} /^spec:$/{print "  shareProcessNamespace: true"}' "$(dirname "$0")/pod.yaml" | kc apply -n "$NS" -f -
kc -n "$NS" wait --for=condition=Ready pod/pair --timeout=60s >/dev/null
kc -n "$NS" exec pair -c sidecar -- ps
