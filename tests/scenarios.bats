#!/usr/bin/env bats
# Structure tests for every scenario folder, plus an optional live loop.
# Offline: every scenario has the 5 files, scripts are executable and shellcheck clean,
#          README has the required sections in order and a Status line.
# Live (LAB_LIVE=1, SCENARIO_GLOB=cka/storage/*): setup -> verify fails -> solution -> verify passes -> reset.
# Run: bats tests/scenarios.bats         Status: not run

setup() {
  ROOT="$(cd "$BATS_TEST_DIRNAME/.." && pwd)"
  cd "$ROOT"
}

scenarios() {
  find cka cks -mindepth 2 -maxdepth 2 -type d -name '[0-9][0-9]-*' | sort
}

@test "at least one scenario exists" {
  [ -n "$(scenarios)" ]
}

@test "every scenario has README, setup, verify, solution, reset" {
  local missing=""
  for d in $(scenarios); do
    for f in README.md setup.sh verify.sh solution.sh reset.sh; do
      [ -f "$d/$f" ] || missing+="$d/$f "
    done
  done
  [ -z "$missing" ] || { echo "missing: $missing"; false; }
}

@test "every scenario script is executable" {
  local bad=""
  for f in $(find cka cks -path '*/[0-9][0-9]-*/*.sh'); do
    [ -x "$f" ] || bad+="$f "
  done
  [ -z "$bad" ] || { echo "not executable: $bad"; false; }
}

@test "every scenario script is shellcheck clean" {
  command -v shellcheck || skip "shellcheck not installed"
  run bash -c "find cka cks -name '*.sh' -print0 | xargs -0 shellcheck -x"
  [ "$status" -eq 0 ] || { echo "$output"; false; }
}

@test "every README has a Status line and the required sections in order" {
  local bad=""
  for d in $(scenarios); do
    python3 tools/check_readme.py "$d/README.md" || bad+="$d "
  done
  [ -z "$bad" ] || { echo "bad README: $bad"; false; }
}

@test "no image uses the latest tag" {
  run grep -rEn 'image: *[^ ]+:latest|image: *[a-z0-9./-]+$' cka cks ai-infra gitops observability 2>/dev/null
  [ "$status" -ne 0 ] || { echo "$output"; false; }
}

@test "no em dashes anywhere in the repo text" {
  run grep -rIl $'\xe2\x80\x94' --exclude-dir=.git .
  [ "$status" -ne 0 ] || { echo "$output"; false; }
}

@test "live: setup, fail, solve, pass, reset" {
  [ "${LAB_LIVE:-0}" = "1" ] || skip "set LAB_LIVE=1 and SCENARIO_GLOB"
  for d in ${SCENARIO_GLOB:?set SCENARIO_GLOB, e.g. cka/storage/*}; do
    "$d/setup.sh"
    if "$d/verify.sh"; then echo "$d: verify passed before solving"; false; fi
    "$d/solution.sh"
    "$d/verify.sh"
    "$d/reset.sh"
  done
}
