#!/usr/bin/env bash
# PASS when answer.txt names the CPU-hungry process and a flame graph SVG exists. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
DIR="$(dirname "$0")"

[[ -f "$DIR/answer.txt" ]] || fail "write the hottest process name to $DIR/answer.txt"
grep -qx "md5sum" "$DIR/answer.txt" || fail "answer.txt says '$(head -1 "$DIR/answer.txt")'; check perf top again"
[[ -s "$DIR/work/flame.svg" ]] || fail "make the flame graph at $DIR/work/flame.svg"
pass "md5sum is the hot process and the flame graph is saved"
