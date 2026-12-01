#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-01

kc -n "$NS" expose deployment web --name web --port 80 --target-port 80 \
  --dry-run=client -o yaml | kc apply -f -
kc -n "$NS" get svc web -o wide
