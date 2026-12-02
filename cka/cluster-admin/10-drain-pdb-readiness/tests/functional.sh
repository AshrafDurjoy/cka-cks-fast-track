#!/usr/bin/env bash
# Functional for B75 on the M1: break drains, show a real drain stalls, run the checker, fix, show the drain now works.
# Needs kind cluster cka with at least one worker. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cka}"
NS=cka-adm-10
fail() { echo "FAIL: $1" >&2; exit 1; }
k() { kubectl --context "$KUBE_CONTEXT" "$@"; }
trap '"$HERE/reset.sh" >/dev/null 2>&1 || true' EXIT
"$HERE/setup.sh"
node="$(k -n "$NS" get pods -l app=web -o jsonpath='{.items[0].spec.nodeName}')"
if k drain "$node" --ignore-daemonsets --delete-emptydir-data --timeout=30s >/dev/null 2>&1; then fail "drain succeeded while budgets block it"; fi
k uncordon "$node" >/dev/null
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify passed before the fix"; fi
"$HERE/solution.sh"
"$HERE/verify.sh" || fail "verify failed after the fix"
k drain "$node" --ignore-daemonsets --delete-emptydir-data --timeout=120s >/dev/null || fail "drain still blocked after the fix"
echo "PASS: drain blocked, checker explained it, fix let the drain finish"
