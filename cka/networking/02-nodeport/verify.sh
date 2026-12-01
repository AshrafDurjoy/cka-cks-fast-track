#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-02

type=$(kc -n "$NS" get svc echo-np -o jsonpath='{.spec.type}' 2>/dev/null) || fail "service echo-np not found"
[[ "$type" == "NodePort" ]] || fail "echo-np is $type, want NodePort"
np=$(kc -n "$NS" get svc echo-np -o jsonpath='{.spec.ports[0].nodePort}')
[[ "$np" == "30080" ]] || fail "nodePort is $np, want 30080"

ips=$(kc get nodes -o jsonpath='{range .items[*]}{.status.addresses[?(@.type=="InternalIP")].address}{" "}{end}')
for ip in $ips; do
  out=$(kc -n "$NS" exec client -- curl -s -m 5 "http://$ip:30080" 2>&1 || true)
  [[ "$out" == *nodeport-ok* ]] || fail "node $ip:30080 did not answer nodeport-ok"
done
pass "echo-np answers on 30080 on nodes: $ips"
