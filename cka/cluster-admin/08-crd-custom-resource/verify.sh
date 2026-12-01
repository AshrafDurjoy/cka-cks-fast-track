#!/usr/bin/env bash
# PASS when the Backup CRD is established, backup nightly exists as asked, and the schema rejects retentionDays 0. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-08

[[ "$(kc get crd backups.lab.example.com -o jsonpath='{.status.conditions[?(@.type=="Established")].status}' 2>/dev/null)" == "True" ]] \
  || fail "CRD backups.lab.example.com is not installed and Established"
kc -n "$NS" get backup nightly >/dev/null 2>&1 || fail "backup nightly not found in $NS"
[[ "$(kc -n "$NS" get backup nightly -o jsonpath='{.spec.schedule}')" == "0 2 * * *" ]] || fail "nightly schedule must be '0 2 * * *'"
[[ "$(kc -n "$NS" get backup nightly -o jsonpath='{.spec.retentionDays}')" == "7" ]] || fail "nightly retentionDays must be 7"
[[ "$(kc -n "$NS" get backup nightly -o jsonpath='{.spec.target}')" == "data" ]] || fail "nightly target must be data"
bad=$(cat <<'EOF'
apiVersion: lab.example.com/v1
kind: Backup
metadata:
  name: invalid
spec:
  schedule: "0 2 * * *"
  retentionDays: 0
EOF
)
if kc -n "$NS" apply --dry-run=server -f - <<<"$bad" >/dev/null 2>&1; then
  fail "the CRD schema accepted retentionDays 0; restore minimum: 1"
fi
pass "Backup CRD established, nightly matches, schema rejects bad input"
