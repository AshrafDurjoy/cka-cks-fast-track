#!/usr/bin/env bats
# Tests for scripts/run-scenario.sh with fake scenarios (no cluster). Written before the script. Status: not run.
# Run: bats tests/run-scenario.bats

setup() {
  ROOT="$(cd "$BATS_TEST_DIRNAME/.." && pwd)"
  RUN="$ROOT/scripts/run-scenario.sh"
  S="$BATS_TEST_TMPDIR/scn"
  mkdir -p "$S"
  # A good scenario: verify passes only after solution writes the state file.
  printf '#!/usr/bin/env bash\nrm -f "%s/fixed"\n' "$S" > "$S/setup.sh"
  printf '#!/usr/bin/env bash\ntouch "%s/fixed"\n' "$S" > "$S/solution.sh"
  printf '#!/usr/bin/env bash\n[ -f "%s/fixed" ]\n' "$S" > "$S/verify.sh"
  printf '#!/usr/bin/env bash\nrm -f "%s/fixed"; echo reset >> "%s/log"\n' "$S" "$S" > "$S/reset.sh"
  chmod +x "$S"/*.sh
}

@test "good scenario passes and is reset" {
  run "$RUN" "$S"
  [ "$status" -eq 0 ]
  [[ "$output" == *"PASS"* ]]
  [ ! -f "$S/fixed" ]
  grep -q reset "$S/log"
}

@test "verify that passes before the fix is reported as weak" {
  printf '#!/usr/bin/env bash\ntrue\n' > "$S/verify.sh"
  run "$RUN" "$S"
  [ "$status" -ne 0 ]
  [[ "$output" == *"verify passes before the solution"* ]]
}

@test "solution that does not fix fails at verify" {
  printf '#!/usr/bin/env bash\ntrue\n' > "$S/solution.sh"
  run "$RUN" "$S"
  [ "$status" -ne 0 ]
  [[ "$output" == *"FAIL"*"verify"* ]]
}

@test "SKIP-CI marker skips with its reason" {
  echo "needs the kubeadm lab" > "$S/SKIP-CI"
  run "$RUN" "$S"
  [ "$status" -eq 0 ]
  [[ "$output" == *"SKIP"*"needs the kubeadm lab"* ]]
}

@test "missing script is a failure, not a pass" {
  rm "$S/solution.sh"
  run "$RUN" "$S"
  [ "$status" -ne 0 ]
}

@test "--all runs every scenario under a root and counts failures" {
  mkdir -p "$BATS_TEST_TMPDIR/root/01-a" "$BATS_TEST_TMPDIR/root/02-b"
  cp "$S"/*.sh "$BATS_TEST_TMPDIR/root/01-a/"
  echo "paid GPU" > "$BATS_TEST_TMPDIR/root/02-b/SKIP-CI"
  run "$RUN" --all "$BATS_TEST_TMPDIR/root"
  [ "$status" -eq 0 ]
  [[ "$output" == *"1 passed, 0 failed, 1 skipped"* ]]
}
