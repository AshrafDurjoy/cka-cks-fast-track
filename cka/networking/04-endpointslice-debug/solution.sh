#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-04

kc -n "$NS" patch svc api --type json -p '[
  {"op":"replace","path":"/spec/selector","value":{"app":"api"}},
  {"op":"replace","path":"/spec/ports/0/targetPort","value":5678}
]'
kc -n "$NS" get endpointslices -l kubernetes.io/service-name=api -o wide
