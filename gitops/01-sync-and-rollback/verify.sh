#!/usr/bin/env bash
# PASS when Argo CD reports demo-web Synced and Healthy and the live image matches Git. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"

kc -n argocd get application demo-web >/dev/null 2>&1 || fail "Application demo-web not found (apply the root app)"
sync="$(kc -n argocd get application demo-web -o jsonpath='{.status.sync.status}')"
health="$(kc -n argocd get application demo-web -o jsonpath='{.status.health.status}')"
[[ "$sync" == "Synced" ]] || fail "demo-web sync status is $sync"
[[ "$health" == "Healthy" ]] || fail "demo-web health is $health"
want="$(grep -m1 'image:' "$HERE/../workloads/demo-web/deployment.yaml" | awk '{print $2}')"
live="$(kc -n demo-web get deploy web -o jsonpath='{.spec.template.spec.containers[0].image}')"
[[ "$live" == "$want" ]] || fail "live image $live differs from Git ($want): drift or a rollback outside Git"
pass "demo-web Synced and Healthy on $live, same as Git"
