#!/usr/bin/env bash
# Functional on kind: the MCP ServiceAccount can read pods and events in payments and nothing else.
# Uses kubectl auth can-i with impersonation. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
SA="system:serviceaccount:mcp:mcp-readonly"
ensure_ns payments
kc apply -f "$HERE/deploy/rbac.yaml" >/dev/null
can() { kc auth can-i "$@" --as "$SA" 2>/dev/null || true; }

[[ "$(can list pods -n payments)" == yes ]] || fail "SA cannot list pods in payments"
[[ "$(can list events -n payments)" == yes ]] || fail "SA cannot list events in payments"
for denied in "delete pods -n payments" "get secrets -n payments" "list pods -n kube-system" \
              "create pods/exec -n payments" "patch deployments -n payments"; do
  # shellcheck disable=SC2086  # word splitting of the verb and resource is intended
  [[ "$(can $denied)" == no ]] || fail "SA can: $denied"
done
pass "MCP identity is read-only: pods and events in payments only"
