#!/usr/bin/env bash
# Reference fix: point targetPort at the container port name that exists. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-11

kc -n "$NS" get deploy web -o jsonpath='{.spec.template.spec.containers[0].ports}'
echo
kc -n "$NS" patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":"web"}]'
kc -n "$NS" get endpointslices -l kubernetes.io/service-name=web
