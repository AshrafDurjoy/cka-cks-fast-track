#!/usr/bin/env bash
# Integration for B89: unit suite, then the command line on the fixture scenario (a full node with a pending pod), checking the three answers
# and the lesson line, plus refusal of bad input. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_who_dies.py" >/dev/null 2>&1 || fail "unit tests"
cd "$HERE"

out="$(python3 who_dies.py fake/scenario.json)"
grep -q 'victims: batch (priority 0)' <<<"$out" || fail "preemption victim changed: $out"
# kubelet eviction: batch (over its request, priority 0) first, payments (within its request) last
ev="$(sed -n '/^2\. /,/^3\. /p' <<<"$out")"
[[ "$(sed -n 2p <<<"$ev")" == *"1. batch"* ]] || fail "eviction should start with batch"
grep -q '4\. payments' <<<"$ev" || fail "eviction should end with payments"
# OOM killer: the high priority api pod with the tiny memory request dies first, the Guaranteed payments pod last
oo="$(sed -n '/^3\. /,$p' <<<"$out")"
[[ "$(sed -n 2p <<<"$oo")" == *"1. api: oom_score_adj 997"* ]] || fail "OOM order should start with api at 997"
grep -q '4\. payments: oom_score_adj -997 (Guaranteed' <<<"$oo" || fail "payments should be protected"
grep -q 'ignores priority' <<<"$out" || fail "lesson line missing"

# the lesson is the difference: eviction puts api second, the OOM killer puts it first
grep -q '2\. api: priority 1000000, using 2.0 GiB against a request of 0.1 GiB (over its request)' <<<"$ev" || fail "api eviction rank"

printf '{"node":{"cpu":0,"memory":1},"pods":[]}' > "${TMPDIR:-/tmp}/who-bad.$$.json"
if python3 who_dies.py "${TMPDIR:-/tmp}/who-bad.$$.json" >/dev/null 2>&1; then rm -f "${TMPDIR:-/tmp}/who-bad.$$.json"; fail "zero cpu node accepted"; fi
rm -f "${TMPDIR:-/tmp}/who-bad.$$.json"
if python3 who_dies.py /no/such/file >/dev/null 2>&1; then fail "missing file accepted"; fi
echo "PASS: the three deciders give three different orders on the fixture, and the lesson line is there"
