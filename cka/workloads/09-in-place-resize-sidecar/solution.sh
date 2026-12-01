#!/usr/bin/env bash
# Resize the sidecar through the pod's resize subresource. Requests stay equal to limits, so the pod keeps
# its Guaranteed QoS class (a resize may not change QoS). Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-09

kc -n "$NS" patch pod app --subresource resize --type=strategic -p \
  '{"spec":{"initContainers":[{"name":"log-shipper","resources":{"requests":{"cpu":"200m"},"limits":{"cpu":"200m"}}}]}}'
kc -n "$NS" get pod app -o jsonpath='{.status.conditions[*].type}{"\n"}'
