#!/usr/bin/env bash
# PASS when the client pod uses the wider local port range through a safe pod sysctl. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-03

kc -n "$NS" wait --for=condition=Ready pod/client --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "pod client is not Ready"
range="$(kc -n "$NS" exec client -- cat /proc/sys/net/ipv4/ip_local_port_range | tr -s '[:space:]' ' ' | sed 's/ $//')"
[[ "$range" == "1024 65000" ]] || fail "ip_local_port_range in client is '$range', want '1024 65000'"
src="$(kc -n "$NS" get pod client -o jsonpath='{.spec.securityContext.sysctls[*].name}')"
[[ "$src" == *"net.ipv4.ip_local_port_range"* ]] || fail "set it with spec.securityContext.sysctls, not a privileged container"
pass "client has ports 1024-65000 for outgoing connections, set per pod"
