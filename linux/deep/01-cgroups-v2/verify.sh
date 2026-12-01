#!/usr/bin/env bash
# PASS when answer.txt holds the pod's real cgroup v2 memory.max and cpu.max values. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
ANS="$(dirname "$0")/answer.txt"

[[ -f "$ANS" ]] || fail "write the two values to $ANS (memory.max on line 1, cpu.max on line 2)"
mem="$(sed -n 1p "$ANS")"
cpu="$(sed -n 2p "$ANS")"
[[ "$mem" == "134217728" ]] || fail "memory.max should be 128Mi in bytes, got '$mem'"
[[ "$cpu" == "25000 100000" ]] || fail "cpu.max should be quota and period for 250m, got '$cpu'"
pass "128Mi is memory.max 134217728; 250m is cpu.max 25000 per 100000 microseconds"
