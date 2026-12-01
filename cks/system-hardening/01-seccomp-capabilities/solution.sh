#!/usr/bin/env bash
# Reference solution: replace the container securityContext. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sh-01

kc -n "$NS" patch deploy worker --type=json -p '[
  {"op":"replace","path":"/spec/template/spec/containers/0/securityContext","value":{
    "privileged":false,"allowPrivilegeEscalation":false,"runAsNonRoot":true,"runAsUser":65534,
    "capabilities":{"drop":["ALL"]},"seccompProfile":{"type":"RuntimeDefault"}}}
]'
kc -n "$NS" rollout status deploy/worker --timeout=120s
