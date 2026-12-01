#!/usr/bin/env bash
# Reference solution: delete the binding, turn off token automount, restart the pods. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-ch-01

kc get clusterrolebinding -o wide | grep "$NS/app" || true
kc delete clusterrolebinding cks-ch-01-app-admin
kc -n "$NS" patch sa app -p '{"automountServiceAccountToken":false}'
kc -n "$NS" rollout restart deploy/app
kc -n "$NS" rollout status deploy/app --timeout=120s
