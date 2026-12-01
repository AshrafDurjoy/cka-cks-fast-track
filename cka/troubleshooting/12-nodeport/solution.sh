#!/usr/bin/env bash
# Reference fix: switch the Service port to TCP. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-12

kc -n "$NS" get svc web
kc -n "$NS" patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/protocol","value":"TCP"}]'
kc -n "$NS" get svc web
