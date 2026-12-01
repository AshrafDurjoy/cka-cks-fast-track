#!/usr/bin/env bats
# Tests for the Lima kubeadm lab. Written before the scripts (TDD).
# Offline tests always run and never start a VM.
# The live test runs only with LAB_LIVE=1 after labs/kubeadm/up.sh.
# Run: bats labs/kubeadm/tests          Status: not run

setup() {
  LAB_DIR="$(cd "$BATS_TEST_DIRNAME/.." && pwd)"
  VERSIONS_FILE="$LAB_DIR/../versions.env"
}

@test "lab scripts exist and are executable" {
  for s in up.sh down.sh ssh.sh; do
    [ -f "$LAB_DIR/$s" ] || { echo "missing $s"; false; }
    [ -x "$LAB_DIR/$s" ] || { echo "not executable $s"; false; }
  done
}

@test "Lima template exists and pins the Ubuntu LTS arm64 image" {
  [ -f "$LAB_DIR/k8s-node.yaml" ]
  grep -q 'arch: "aarch64"' "$LAB_DIR/k8s-node.yaml"
  grep -q 'ubuntu-24.04-server-cloudimg-arm64' "$LAB_DIR/k8s-node.yaml"
}

@test "lab scripts are shellcheck clean" {
  command -v shellcheck || skip "shellcheck not installed"
  run shellcheck -x "$LAB_DIR"/*.sh
  [ "$status" -eq 0 ] || { echo "$output"; false; }
}

@test "up.sh sources versions.env and passes KUBEADM_MINOR to the template" {
  grep -q 'versions.env' "$LAB_DIR/up.sh"
  # shellcheck disable=SC1090
  source "$VERSIONS_FILE"
  run env DRY_RUN=1 "$LAB_DIR/up.sh"
  [ "$status" -eq 0 ] || { echo "$output"; false; }
  [[ "$output" == *"KUBEADM_MINOR=$KUBEADM_MINOR"* ]]
  [[ "$output" == *".param.KUBEADM_MINOR=\"$KUBEADM_MINOR\""* ]]
}

@test "up.sh dry run plans both nodes and the kubeadm-lab context" {
  run env DRY_RUN=1 "$LAB_DIR/up.sh"
  [ "$status" -eq 0 ]
  [[ "$output" == *"k8s-cp"* ]]
  [[ "$output" == *"k8s-w1"* ]]
  [[ "$output" == *"context=kubeadm-lab"* ]]
}

@test "template reads the Kubernetes minor from the KUBEADM_MINOR param" {
  grep -q 'PARAM_KUBEADM_MINOR' "$LAB_DIR/k8s-node.yaml"
  grep -q 'pkgs.k8s.io/core:/stable:/v' "$LAB_DIR/k8s-node.yaml"
}

@test "ssh.sh with no arguments exits 2" {
  run "$LAB_DIR/ssh.sh"
  [ "$status" -eq 2 ]
  [[ "$output" == *"usage"* ]]
}

@test "ssh.sh with a node but no -- exits 2" {
  run "$LAB_DIR/ssh.sh" k8s-cp hostname
  [ "$status" -eq 2 ]
}

@test "ssh.sh with -- but no command exits 2" {
  run "$LAB_DIR/ssh.sh" k8s-cp --
  [ "$status" -eq 2 ]
}

# bats test_tags=live
@test "live: both nodes are Ready" {
  [ "${LAB_LIVE:-0}" = "1" ] || skip "set LAB_LIVE=1 after labs/kubeadm/up.sh"
  local kcfg="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
  for n in k8s-cp k8s-w1; do
    run kubectl --kubeconfig "$kcfg" --context kubeadm-lab get node "$n" \
      -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}'
    [ "$status" -eq 0 ]
    [ "$output" = "True" ] || { echo "$n Ready=$output"; false; }
  done
}
