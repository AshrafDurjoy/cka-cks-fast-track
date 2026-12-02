#!/usr/bin/env bash
# PASS when the log-shipper sidecar runs with 200m CPU, the pod is the same pod (same UID), and the
# sidecar did not restart. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-09
HERE="$(cd "$(dirname "$0")" && pwd)"

uid="$(kc -n "$NS" get pod app -o jsonpath='{.metadata.uid}')"
[[ "$uid" == "$(cat "$HERE/.uid" 2>/dev/null)" ]] || fail "pod app was recreated (UID changed): resize it in place instead"
want="$(kc -n "$NS" get pod app -o jsonpath='{.spec.initContainers[?(@.name=="log-shipper")].resources.limits.cpu}')"
[[ "$want" == "200m" ]] || fail "spec asks for '$want' CPU for log-shipper, want 200m"
for _ in $(seq "${VERIFY_TIMEOUT:-30}"); do
  got="$(kc -n "$NS" get pod app -o jsonpath='{.status.initContainerStatuses[?(@.name=="log-shipper")].resources.limits.cpu}')"
  [[ "$got" == "200m" ]] && break
  sleep 1
done
[[ "$got" == "200m" ]] || fail "kubelet reports '$got' for log-shipper: resize not applied yet (check PodResizePending or PodResizeInProgress conditions)"
rc="$(kc -n "$NS" get pod app -o jsonpath='{.status.initContainerStatuses[?(@.name=="log-shipper")].restartCount}')"
[[ "$rc" == "0" ]] || fail "log-shipper restarted $rc times; CPU resize should not need a restart"
pass "log-shipper resized to 200m in place, same pod, no restart"
