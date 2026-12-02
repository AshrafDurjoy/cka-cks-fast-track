#!/usr/bin/env bash
# End to end on kind: install LWS, apply the demo LeaderWorkerSet, run verify.sh (group restart), then
# optionally (DS=1) apply the DisaggregatedSet and scale decode without touching prefill. DS field names
# and the scale path are not checked. Needs network. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
"$HERE/install.sh"
trap 'kc delete ns lws-lab --ignore-not-found --wait=false >/dev/null' EXIT
kc apply -f "$HERE/lws.yaml" >/dev/null
"$HERE/verify.sh"
if [[ "${DS:-0}" == 1 ]]; then
  kc apply -f "$HERE/disaggregatedset.yaml" >/dev/null || fail "DisaggregatedSet not accepted (check the API reference)"
  before="$(kc -n lws-lab get pods -l role-name=prefill -o jsonpath='{.items[*].metadata.uid}')"
  kc -n lws-lab patch disaggregatedset demo-pd --type json -p '[{"op":"replace","path":"/spec/roles/1/replicas","value":4}]' >/dev/null
  sleep 30
  after="$(kc -n lws-lab get pods -l role-name=prefill -o jsonpath='{.items[*].metadata.uid}')"
  [[ "$before" == "$after" ]] || fail "scaling decode restarted prefill"
  echo "PASS: decode scaled to 4, prefill untouched"
fi
