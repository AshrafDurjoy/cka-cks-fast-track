#!/usr/bin/env bats
# Tests for coding/gate/run.sh. Written before the runner. Status: not run.
# Run: bats coding/gate/tests/run.bats

setup() {
  ROOT="$(cd "$BATS_TEST_DIRNAME/../../.." && pwd)"
  RUN="$ROOT/coding/gate/run.sh"
  export GATE_LOG="$BATS_TEST_TMPDIR/gate-log.md"
}

@test "--list shows 6 pairs" {
  run "$RUN" --list
  [ "$status" -eq 0 ]
  [ "$(echo "$output" | grep -c '^pair ')" -eq 6 ]
}

@test "--check runs the worked solutions for one pair and passes" {
  run "$RUN" --check 3
  [ "$status" -eq 0 ]
}

@test "unknown pair number is refused" {
  run "$RUN" --check 9
  [ "$status" -ne 0 ]
}

@test "--record appends a row with PASS only when tests pass within 45 minutes" {
  run "$RUN" --record 2 30 ok
  [ "$status" -eq 0 ]
  run "$RUN" --record 2 50 ok
  run "$RUN" --record 2 20 fail
  grep -q '| 2 | 30 | ok | PASS |' "$GATE_LOG"
  grep -q '| 2 | 50 | ok | FAIL |' "$GATE_LOG"
  grep -q '| 2 | 20 | fail | FAIL |' "$GATE_LOG"
}

@test "--streak counts trailing passes" {
  "$RUN" --record 1 40 ok
  "$RUN" --record 4 50 ok
  "$RUN" --record 5 30 ok
  "$RUN" --record 6 44 ok
  run "$RUN" --streak
  [ "$output" = "2" ]
}
