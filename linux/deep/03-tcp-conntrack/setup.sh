#!/usr/bin/env bash
# Client pod with the default local port range. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-03

ensure_ns "$NS"
kc apply -n "$NS" -f "$(dirname "$0")/pod.yaml"
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=60s >/dev/null
echo "Task: client runs out of source ports under load (TIME_WAIT). Give it ports 1024-65000, for this pod only, without privileges."
