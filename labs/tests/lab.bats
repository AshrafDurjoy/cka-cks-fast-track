#!/usr/bin/env bats
# Tests for the kind lab scripts. Written before the scripts (TDD).
# Offline tests always run. Live tests run only with LAB_LIVE=1 and a running Colima.
# Run: bats labs/tests/lab.bats          Status: not run

setup() {
  ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd)"
  LABS="$ROOT/labs"
}

@test "lab scripts exist and are executable" {
  for s in lab-up.sh lab-down.sh lab-rebuild.sh preflight.sh; do
    [ -x "$LABS/$s" ]
  done
}

@test "lab scripts are shellcheck clean" {
  command -v shellcheck || skip "shellcheck not installed"
  run shellcheck "$LABS"/*.sh
  [ "$status" -eq 0 ]
}

@test "kind config has 1 control plane and 2 workers" {
  run grep -c 'role: control-plane' "$LABS/kind-config.yaml"
  [ "$output" -eq 1 ]
  run grep -c 'role: worker' "$LABS/kind-config.yaml"
  [ "$output" -eq 2 ]
}

@test "kind config labels control plane ingress-ready and maps ports" {
  grep -q 'ingress-ready=true' "$LABS/kind-config.yaml"
  grep -q 'hostPort: 8080' "$LABS/kind-config.yaml"
  grep -q 'hostPort: 8443' "$LABS/kind-config.yaml"
}

@test "lab-up.sh reads versions.env and uses the pinned node image" {
  grep -q 'versions.env' "$LABS/lab-up.sh"
  grep -q 'KIND_NODE_IMAGE' "$LABS/lab-up.sh"
}

@test "lab-up.sh rejects an unknown cluster name with exit 2" {
  run "$LABS/lab-up.sh" --name 'Bad Name!'
  [ "$status" -eq 2 ]
}

@test "preflight reports every missing tool and exits 1 when a tool is missing" {
  run env PATH="/usr/bin:/bin" "$LABS/preflight.sh"
  [ "$status" -eq 1 ]
  [[ "$output" == *"missing: kind"* ]]
}

@test "live: rebuild produces 3 Ready nodes" {
  [ "${LAB_LIVE:-0}" = "1" ] || skip "set LAB_LIVE=1 to run against a real cluster"
  run "$LABS/lab-rebuild.sh"
  [ "$status" -eq 0 ]
  run kubectl --context kind-cka get nodes --no-headers
  [ "$(echo "$output" | grep -c ' Ready ')" -eq 3 ]
}
