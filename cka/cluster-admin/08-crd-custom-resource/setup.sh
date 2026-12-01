#!/usr/bin/env bash
# Empty namespace; crd.yaml is in this folder. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-08

ensure_ns "$NS"
cat <<EOF
Task:
1. Install the CRD in $HERE/crd.yaml and confirm it is Established.
2. Use kubectl explain to read the Backup spec fields.
3. Create Backup nightly in $NS: schedule "0 2 * * *", retentionDays 7, target data.
4. Show that a Backup with retentionDays 0 is rejected.
EOF
