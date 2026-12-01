#!/usr/bin/env bash
# Reference solution: install the CRD, explain it, create a custom resource. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-08

kc apply -f "$HERE/crd.yaml"
kc wait --for=condition=Established crd/backups.lab.example.com --timeout=60s
kc explain backup.spec
kc apply -n "$NS" -f - <<'EOF'
apiVersion: lab.example.com/v1
kind: Backup
metadata:
  name: nightly
spec:
  schedule: "0 2 * * *"
  retentionDays: 7
  target: data
EOF
kc -n "$NS" get backups
