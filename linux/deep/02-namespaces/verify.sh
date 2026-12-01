#!/usr/bin/env bash
# PASS when the sidecar can see the app container's process. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-02

kc -n "$NS" wait --for=condition=Ready pod/pair --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "pod pair is not Ready"
procs="$(kc -n "$NS" exec pair -c sidecar -- ps)"
[[ "$procs" == *"sleep 3601"* ]] || fail "sidecar cannot see the app's 'sleep 3601': the PID namespace is not shared"
pass "sidecar sees the app process: the pod shares one PID namespace"
