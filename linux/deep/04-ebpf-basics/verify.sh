#!/usr/bin/env bash
# PASS when answer.txt names the process that opens the most files, found with eBPF. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
ANS="$(dirname "$0")/answer.txt"

[[ -f "$ANS" ]] || fail "write the top process name from your bpftrace count to $ANS"
grep -qx "cat" "$ANS" || fail "answer.txt says '$(head -1 "$ANS")'; look again at the counts per comm"
pass "the noisy pod's cat loop is the top caller of openat"
