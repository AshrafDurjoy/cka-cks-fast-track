#!/usr/bin/env bash
# Reference fix: a namespaced Role and RoleBinding. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-10

kc -n "$NS" create role pod-reader --verb=get,list,watch --resource=pods
kc -n "$NS" create rolebinding app-pod-reader --role=pod-reader --serviceaccount="$NS:app"
kc auth can-i list pods -n "$NS" --as="system:serviceaccount:$NS:app"
