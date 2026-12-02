#!/usr/bin/env bash
# PASS when pdb_check finds no blockers in the namespace and a budget still protects web. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-adm-10
n="$(kc -n "$NS" get pdb -o name 2>/dev/null | wc -l | tr -d ' ')"
[[ "$n" -ge 1 ]] || fail "no budget left; keep one that protects web, with room for one eviction"
out="$(kc -n "$NS" get pods,pdb -o json | python3 "$HERE/pdb_check.py")" || fail "drain blockers remain: $out"
pass "no drain blockers and $n budget(s) still protect web"
