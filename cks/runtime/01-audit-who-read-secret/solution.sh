#!/usr/bin/env bash
# Reference solution: search the audit log on the kind control plane. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../_domain.sh
source "$HERE/../_domain.sh"

cp_exec grep '"name":"db-pass"' /var/log/kubernetes/audit/audit.log \
  | grep '"verb":"get"' \
  | python3 -c 'import json,sys
for line in sys.stdin:
    e = json.loads(line)
    who = (e.get("impersonatedUser") or e.get("user") or {}).get("username", "")
    if who.startswith("system:serviceaccount:"):
        print(who)' \
  | sort -u | tee "$HERE/answer.txt"
