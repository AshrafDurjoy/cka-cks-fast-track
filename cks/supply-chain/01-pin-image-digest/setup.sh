#!/usr/bin/env bash
# Deployment api uses a mutable tag. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sc-01

ensure_ns "$NS"
kc -n "$NS" create deploy api --image=nginx:1.27.3 --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" rollout status deploy/api --timeout=120s
echo "Task: pin $NS/api to the exact image it runs now, by sha256 digest, so a re-pushed tag cannot change it."
