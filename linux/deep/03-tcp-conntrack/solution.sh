#!/usr/bin/env bash
# ip_local_port_range is a namespaced, safe sysctl, so a pod may set it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-03

kc -n "$NS" delete pod client --wait=true
awk '{print} /^spec:$/{print "  securityContext:\n    sysctls:\n      - name: net.ipv4.ip_local_port_range\n        value: \"1024 65000\""}' \
  "$(dirname "$0")/pod.yaml" | kc apply -n "$NS" -f -
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=60s >/dev/null
kc -n "$NS" exec client -- cat /proc/sys/net/ipv4/ip_local_port_range
