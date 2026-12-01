#!/usr/bin/env bash
# Reference fix: point the selector at app=api and targetPort at the named container port. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-05

kc -n "$NS" get pods --show-labels
kc -n "$NS" patch svc api --type=merge \
  -p '{"spec":{"selector":{"app":"api"},"ports":[{"port":80,"targetPort":"http"}]}}'
kc -n "$NS" get endpointslices -l kubernetes.io/service-name=api
