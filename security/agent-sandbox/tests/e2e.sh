#!/usr/bin/env bash
# End to end on kind: install gVisor and Agent Sandbox, apply the lab, see the warm pool produce
# sandboxes, run agent-style Python in one, prove it cannot leave, then clean up. Status names and
# labels on Sandbox objects are not checked. Needs network on the M1. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=agent-sandbox
"$HERE/install.sh"
trap 'kc -n "$NS" delete sandboxclaim task-0001 --ignore-not-found >/dev/null' EXIT
"$HERE/verify.sh"

wait_for 180 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get sandboxes -o name | wc -l) -ge 1 ]]" \
  || fail "warm pool made no sandboxes"
POD="$(kc -n "$NS" get pods -o jsonpath='{range .items[?(@.spec.runtimeClassName=="gvisor")]}{.metadata.name}{"\n"}{end}' | grep -v '^probe$' | head -1)"
[[ -n "$POD" ]] || fail "no gVisor sandbox pod found"
out="$(kc -n "$NS" exec "$POD" -- python3 -c 'import urllib.request
print(sum(range(10)))
try:
    urllib.request.urlopen("http://1.1.1.1", timeout=5); print("OPEN")
except Exception as e:
    print("BLOCKED")')"
grep -qx 45 <<<"$(sed -n 1p <<<"$out")" || fail "python did not run: $out"
grep -qx BLOCKED <<<"$(sed -n 2p <<<"$out")" || fail "sandbox reached the internet: $out"
pass "sandbox $POD ran agent code under gVisor with egress blocked"
