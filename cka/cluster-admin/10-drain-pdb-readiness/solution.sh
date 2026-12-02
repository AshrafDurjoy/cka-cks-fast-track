#!/usr/bin/env bash
# Keep one budget that leaves room for one eviction: delete web-b and set web-a to minAvailable 2. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-adm-10
kc -n "$NS" delete pdb web-b --ignore-not-found
kc -n "$NS" patch pdb web-a --type=merge -p '{"spec":{"minAvailable":2}}'
