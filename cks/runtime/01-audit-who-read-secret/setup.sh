#!/usr/bin/env bash
# A secret, a service account allowed to read it, and one read made as that account. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-rt-01

rm -f "$HERE/answer.txt"
ensure_ns "$NS"
kc -n "$NS" create secret generic db-pass --from-literal=password=changeme-demo --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" create serviceaccount reporter --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" create serviceaccount auditor --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" create role secret-reader --verb=get --resource=secrets --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" create rolebinding secret-reader --role=secret-reader --serviceaccount="$NS:reporter" --serviceaccount="$NS:auditor" \
  --dry-run=client -o yaml | kc -n "$NS" apply -f -
kc -n "$NS" get secret db-pass --as="system:serviceaccount:$NS:reporter" >/dev/null
echo "Task: two service accounts may read secret $NS/db-pass. Find which one did, from the API server audit log, and write its full name to $HERE/answer.txt."
