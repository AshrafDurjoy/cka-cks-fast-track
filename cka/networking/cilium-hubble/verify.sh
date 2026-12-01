#!/usr/bin/env bash
# PASS when the client reaches http://web by name. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cilium}"
kc -n cilium-lab get netpol client-egress >/dev/null 2>&1 || fail "policy client-egress is missing; keep it and fix it instead of deleting it"
kc -n cilium-lab exec deploy/client -- wget -qO- -T 5 http://web 2>/dev/null | grep -q 'Welcome to nginx' \
  || fail "client cannot reach http://web by name (is DNS allowed? try: hubble observe --verdict DROPPED)"
pass "client reaches web by name and the policy is still in place"
