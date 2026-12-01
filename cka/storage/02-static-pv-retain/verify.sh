#!/usr/bin/env bash
# PASS when the Released PV pv-logs is bound to a new claim logs2 and the old data is readable. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-02

kc get pv pv-logs >/dev/null 2>&1 || fail "pv pv-logs was deleted; it holds the data you must keep"
[[ "$(kc get pv pv-logs -o jsonpath='{.spec.persistentVolumeReclaimPolicy}')" == "Retain" ]] || fail "pv-logs must keep reclaimPolicy Retain"
[[ "$(kc get pv pv-logs -o jsonpath='{.status.phase}')" == "Bound" ]] || fail "pv-logs is $(kc get pv pv-logs -o jsonpath='{.status.phase}'), want Bound"
[[ "$(kc get pv pv-logs -o jsonpath='{.spec.claimRef.name}')" == "logs2" ]] || fail "pv-logs must be bound to claim logs2"
kc -n "$NS" wait --for=condition=Ready pod/reader --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "pod reader is not Ready"
out="$(kc -n "$NS" exec reader -- cat /data/marker 2>/dev/null || true)"
[[ "$out" == "keep-me" ]] || fail "reader cannot see the old data (/data/marker should say keep-me)"
pass "pv-logs reused by logs2 with its data intact"
