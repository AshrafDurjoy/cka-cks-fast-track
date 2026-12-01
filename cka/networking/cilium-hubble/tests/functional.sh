#!/usr/bin/env bash
# Functional for B74 on the M1: break DNS, show the client fails, read the drops from Hubble through the explainer,
# fix, verify. Needs kind cluster "cilium" with Cilium and Hubble (install.sh). The hubble binary is assumed to be
# inside the cilium agent pod (from memory, not checked); otherwise port-forward and use a local hubble. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cilium}"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap '"$HERE/reset.sh" >/dev/null 2>&1 || true' EXIT
"$HERE/setup.sh"
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify passed before the fix"; fi
kubectl --context "$KUBE_CONTEXT" -n cilium-lab exec deploy/client -- wget -qO- -T 3 http://web >/dev/null 2>&1 || true
flows="$(kubectl --context "$KUBE_CONTEXT" -n kube-system exec ds/cilium -- hubble observe --verdict DROPPED --namespace cilium-lab -o json --last 100)"
python3 "$HERE/hubble_explain.py" <<<"$flows" | grep -q 'DNS is blocked' || fail "explainer did not find the DNS drop"
"$HERE/solution.sh"
sleep 3
"$HERE/verify.sh" || fail "verify failed after the fix"
echo "PASS: broken, explained from Hubble flows, fixed"
