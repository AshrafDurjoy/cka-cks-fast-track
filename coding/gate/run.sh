#!/usr/bin/env bash
# Coding gate runner (M25): 2 mediums, 45 minutes, cold. Bash 3.2 safe. Status: not run.
#   coding/gate/run.sh            pick a random pair, blank it, time you, test, log the result
#   coding/gate/run.sh 4          same with pair 4
#   coding/gate/run.sh --list     show the pairs
#   coding/gate/run.sh --check N  run the worked solutions for pair N (sanity check)
#   coding/gate/run.sh --streak   passes in a row at the end of the log (gate: 4)
#   coding/gate/run.sh --record N MINUTES ok|fail   append a row by hand
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
LOG="${GATE_LOG:-$HERE/gate-log.md}"
LIMIT=45

valid_pair() { case "$1" in [1-6]) return 0 ;; *) echo "pair must be 1-6" >&2; return 1 ;; esac; }

problems() {
  grep -E '^def ' "$ROOT/coding/gate_p$1.py" | sed -E 's/^def ([a-z_]+).*/\1/' | tr '\n' ' '
}

ensure_log() {
  if [ ! -f "$LOG" ]; then
    printf '%s\n\n%s\n%s\n' "# Coding gate log (M25)" \
      "| Date | Pair | Minutes | Tests | Result |" "| --- | --- | --- | --- | --- |" > "$LOG"
  fi
}

record() {
  local pair="$1" minutes="$2" tests="$3" result=FAIL
  valid_pair "$pair" || return 1
  if [ "$tests" = "ok" ] && [ "$minutes" -le "$LIMIT" ]; then result=PASS; fi
  ensure_log
  echo "| $(date +%Y-%m-%d) | $pair | $minutes | $tests | $result |" >> "$LOG"
  echo "$result"
}

streak() {
  [ -f "$LOG" ] || { echo 0; return; }
  grep -E '\| (PASS|FAIL) \|$' "$LOG" | awk -F'|' '{gsub(/ /,"",$6); print $6}' \
    | awk '{ if ($1=="PASS") n++; else n=0 } END { print n+0 }'
}

run_tests() { (cd "$ROOT" && python3 -m unittest "coding.tests.test_gate.Pair$1"); }

case "${1:-}" in
  --list)
    for n in 1 2 3 4 5 6; do echo "pair $n: $(problems "$n")"; done ;;
  --check)
    valid_pair "${2:-}" || exit 2
    run_tests "$2" ;;
  --streak)
    streak ;;
  --record)
    record "${2:-}" "${3:-0}" "${4:-fail}" ;;
  -h|--help)
    sed -n '2,9p' "$0" ;;
  *)
    pair="${1:-$(( RANDOM % 6 + 1 ))}"
    valid_pair "$pair" || exit 2
    python3 "$ROOT/coding/blank.py" "gate_p$pair" >/dev/null
    echo "Pair $pair: $(problems "$pair")"
    echo "Edit coding/practice/gate_p$pair.py. Specs: coding/tests/test_gate.py class Pair$pair."
    echo "Timer started for $LIMIT minutes. Press Enter when done."
    start=$(date +%s)
    read -r _
    minutes=$(( ( $(date +%s) - start + 59 ) / 60 ))
    if (cd "$ROOT" && CODING_PRACTICE=1 python3 -m unittest "coding.tests.test_gate.Pair$pair"); then tests=ok; else tests=fail; fi
    record "$pair" "$minutes" "$tests"
    echo "Streak: $(streak) of 4"
    ;;
esac
