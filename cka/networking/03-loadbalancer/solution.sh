#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-03

kc -n "$NS" expose deployment shop --name shop-lb --type LoadBalancer \
  --port 80 --target-port 5678 --dry-run=client -o yaml | kc apply -f -
