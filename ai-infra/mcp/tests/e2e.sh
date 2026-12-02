#!/usr/bin/env bash
# End to end on kind: a crashlooping pod in payments; the stdio MCP server, running as the read-only
# ServiceAccount (via a kubeconfig context for that SA), reports it. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
CTX="${KUBE_CONTEXT:-kind-cka}"
ensure_ns payments
kc apply -f "$HERE/deploy/rbac.yaml" >/dev/null
kc -n payments run crashy --image=busybox:1.36.1 --restart=Always -- sh -c 'exit 1' >/dev/null 2>&1 || true
trap 'kc -n payments delete pod crashy --ignore-not-found >/dev/null; kubectl config delete-context mcp-sa >/dev/null 2>&1 || true' EXIT
wait_for 90 bash -c "kubectl --context $CTX -n payments get pod crashy -o jsonpath='{.status.containerStatuses[0].restartCount}' | grep -qv '^0$'"

# A context that authenticates as the SA, so the API server enforces read-only for real.
TOKEN="$(kc -n mcp create token mcp-readonly --duration=10m)"
CLUSTER="$(kubectl config view -o jsonpath="{.contexts[?(@.name==\"$CTX\")].context.cluster}")"
kubectl config set-credentials mcp-sa --token="$TOKEN" >/dev/null
kubectl config set-context mcp-sa --cluster="$CLUSTER" --user=mcp-sa >/dev/null

out="$(cd "$HERE" && printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_pods","arguments":{"namespace":"payments"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_pods","arguments":{"namespace":"kube-system"}}}' \
  | MCP_CLAIMS='{"iss":"https://idp.example.test","sub":"e2e","role":"sre"}' python3 stdio.py --context mcp-sa 2>/dev/null)"
grep -q 'crashy' <<<"$(sed -n 1p <<<"$out")" || fail "list_pods did not show crashy: $out"
grep -q 'kubectl failed' <<<"$(sed -n 2p <<<"$out")" || fail "kube-system was readable: $out"
pass "agent sees the crashloop in payments and is refused kube-system by RBAC"
