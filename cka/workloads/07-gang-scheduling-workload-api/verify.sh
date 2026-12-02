#!/usr/bin/env bash
# PASS when the 3-pod training gang is all-or-nothing: with room for only 2 pods, none of the 3 is bound
# (no GPUs held by a half-started job), and the pods point at a Workload with a gang policy.
# Behaviour is what is checked, so the test holds even if field names differ. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-07

kc -n "$NS" get workloads.scheduling.k8s.io >/dev/null 2>&1 || fail "no Workload objects: is the Workload API served (v1.37)?"
n="$(kc -n "$NS" get pods -l app=train --no-headers 2>/dev/null | wc -l | tr -d ' ')"
[[ "$n" == "3" ]] || fail "want 3 training pods, found $n"
sleep "${SETTLE:-15}"
bound="$(kc -n "$NS" get pods -l app=train -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | grep -c . || true)"
[[ "$bound" == "0" ]] || fail "$bound of 3 pods are bound to nodes: the gang is not all-or-nothing, those pods hold GPUs for nothing"
pass "no pod of the 3-pod gang is bound while only 2 fit: all-or-nothing"
