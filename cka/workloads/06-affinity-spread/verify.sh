#!/usr/bin/env bash
# PASS when cache runs 2 replicas on 2 different nodes through required pod anti-affinity. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-06

kc -n "$NS" rollout status deploy/cache --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "cache is not fully rolled out"
key="$(kc -n "$NS" get deploy cache -o jsonpath='{.spec.template.spec.affinity.podAntiAffinity.requiredDuringSchedulingIgnoredDuringExecution[0].topologyKey}')"
[[ "$key" == "kubernetes.io/hostname" ]] || fail "need required podAntiAffinity with topologyKey kubernetes.io/hostname"
nodes="$(kc -n "$NS" get pods -l app=cache -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort -u | wc -l | tr -d ' ')"
[[ "$nodes" == "2" ]] || fail "cache pods are on $nodes distinct node(s), want 2"
pref="$(kc -n "$NS" get deploy cache -o jsonpath='{.spec.template.spec.affinity.nodeAffinity.preferredDuringSchedulingIgnoredDuringExecution[0].preference.matchExpressions[0].key}')"
[[ "$pref" == "tier" ]] || fail "need a preferred nodeAffinity on label tier=cache"
pass "cache is spread across 2 nodes and prefers tier=cache nodes"
