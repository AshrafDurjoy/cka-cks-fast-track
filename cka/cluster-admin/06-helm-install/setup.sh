#!/usr/bin/env bash
# Empty namespace and a local chart in ./chart. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-06

command -v helm >/dev/null || fail "helm is not installed (make bootstrap)"
ensure_ns "$NS"
cat <<EOF
Task, using the chart in $HERE/chart:
1. Install release web in $NS with values-prod.yaml.
2. Upgrade it, keeping those values, with image.tag=1.27.4.
3. Roll back to revision 1.
EOF
