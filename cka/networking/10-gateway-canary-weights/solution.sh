#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-10

kc -n "$NS" patch httproute app --type merge -p '{"spec":{"rules":[{"backendRefs":[
  {"name":"app-v1","port":80,"weight":80},
  {"name":"app-v2","port":80,"weight":20}]}]}}'
