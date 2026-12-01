#!/usr/bin/env bash
# Creates cks-mv-03 with a plain Secret written before encryption is on. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-mv-03

require_tool docker
docker inspect "$KIND_CP" >/dev/null 2>&1 || { echo "ERROR: container $KIND_CP not found. Run cks/_lab/up.sh" >&2; exit 1; }
ensure_ns "$NS"
kc -n "$NS" delete secret db-creds --ignore-not-found >/dev/null
kc -n "$NS" create secret generic db-creds --from-literal=password=S3cr3t-Plain-Text
echo "Setup done. Secret $NS/db-creds is stored in etcd without encryption (unless an earlier run left encryption on)."
