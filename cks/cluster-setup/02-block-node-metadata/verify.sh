#!/usr/bin/env bash
# PASS when a policy selecting all pods allows egress to 0.0.0.0/0 except 169.254.169.254/32
# and normal egress (DNS and the catalog service) still works. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
NS=cks-cs-02

kc get ns "$NS" >/dev/null 2>&1 || fail "namespace $NS missing, run setup.sh"

ok=""
for np in $(kc -n "$NS" get networkpolicy -o jsonpath='{.items[*].metadata.name}'); do
  sel=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.podSelector}')
  types=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{.spec.policyTypes[*]}')
  blocks=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{range .spec.egress[*].to[*]}{.ipBlock.cidr}{" except="}{.ipBlock.except[*]}{"\n"}{end}')
  if [[ "$sel" == "{}" && "$types" == *Egress* ]] && grep -q '^0\.0\.0\.0/0 except=.*169\.254\.169\.254/32' <<<"$blocks"; then
    ok=$np
  fi
done
[[ -n "$ok" ]] || fail "no egress policy with podSelector {} and ipBlock 0.0.0.0/0 except 169.254.169.254/32"

# No other policy may re-open the metadata IP: an ipBlock that covers it must carry the except.
all_blocks=$(kc -n "$NS" get networkpolicy -o jsonpath='{range .items[*]}{range .spec.egress[*].to[*]}{.ipBlock.cidr}{" except="}{.ipBlock.except[*]}{"\n"}{end}{end}')
while read -r line; do
  if [[ -z "$line" || "$line" == except=* ]]; then
    continue
  fi
  cidr=${line%% except=*}
  if [[ ( "$cidr" == 0.0.0.0/0 || "$cidr" == 169.254.* ) && "${line#* except=}" != *169.254.169.254/32* ]]; then
    fail "egress ipBlock without the metadata except: $line"
  fi
done <<<"$all_blocks"

# A rule with no `to` allows every destination, metadata included.
for np in $(kc -n "$NS" get networkpolicy -o jsonpath='{.items[*].metadata.name}'); do
  tos=$(kc -n "$NS" get networkpolicy "$np" -o jsonpath='{range .spec.egress[*]}{"["}{.to}{"]"}{end}')
  if [[ "$tos" == *"[]"* ]]; then
    fail "policy $np has an egress rule with no 'to', which re-opens 169.254.169.254"
  fi
done

kc -n "$NS" exec workload -- wget -qO- -T 5 http://catalog >/dev/null 2>&1 \
  || fail "workload cannot reach catalog, the policy blocks too much (check DNS and in-cluster egress)"
pass "egress open except node metadata via $ok"
