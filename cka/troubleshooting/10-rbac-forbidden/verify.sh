#!/usr/bin/env bash
# PASS when service account app can list pods in its namespace and nothing more. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-10
SA="system:serviceaccount:${NS}:app"

can() { kc auth can-i "$@" --as="$SA" 2>/dev/null || true; }

[[ "$(can list pods -n "$NS")" == "yes" ]] || fail "app cannot list pods in $NS"
[[ "$(can get pods -n "$NS")" == "yes" ]] || fail "app cannot get pods in $NS"
[[ "$(can delete pods -n "$NS")" == "no" ]] || fail "app can delete pods: too much access"
[[ "$(can list secrets -n "$NS")" == "no" ]] || fail "app can list secrets: too much access"
[[ "$(can list pods -n default)" == "no" ]] || fail "app can list pods in default: use a Role, not a ClusterRole binding"
pass "app can get and list pods in $NS only"
