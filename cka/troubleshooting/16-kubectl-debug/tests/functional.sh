#!/usr/bin/env bash
# Functional for the kubectl debug lab on the M1: setup, verify must fail, solution, verify must pass, reset. Needs kind cluster cka.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cka}"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap '"$HERE/reset.sh" >/dev/null 2>&1 || true' EXIT
"$HERE/setup.sh"
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify passed before the fix"; fi
"$HERE/solution.sh"
"$HERE/verify.sh" || fail "verify failed after the solution"
# a lazy answer must not pass: right IP written by hand but no ephemeral container
"$HERE/reset.sh" >/dev/null
"$HERE/setup.sh" >/dev/null
kubectl --context "$KUBE_CONTEXT" -n cka-ts-16 get pod nosh -o jsonpath='{.status.podIP}' > "$HERE/answer.txt"
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify accepted an answer made without kubectl debug"; fi
echo "PASS: broken fails, the solution passes, a copied answer without an ephemeral container is refused"
