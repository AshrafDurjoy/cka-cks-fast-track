#!/usr/bin/env bats
# Tests for the kind CKS lab and the CKS scenario layout. Status: not run.
# Static tests run anywhere. Live tests run only with LAB_LIVE=1 and a running cluster `cks`.
#   bats cks/_lab/tests/cks-lab.bats
#   LAB_LIVE=1 bats cks/_lab/tests/cks-lab.bats

setup() {
  LAB_DIR="$(cd "$(dirname "$BATS_TEST_FILENAME")/.." && pwd)"
  REPO_ROOT="$(cd "$LAB_DIR/../.." && pwd)"
  CONFIG="$LAB_DIR/kind-cks.yaml"
}

live_only() {
  [ "${LAB_LIVE:-0}" = "1" ] || skip "set LAB_LIVE=1 to run live checks"
}

@test "lab files exist" {
  for f in kind-cks.yaml audit-policy.yaml admission-config.yaml up.sh down.sh kubeadm.sh README.md; do
    [ -f "$LAB_DIR/$f" ] || { echo "missing $f"; return 1; }
  done
}

@test "lab scripts are executable" {
  for f in up.sh down.sh; do
    [ -x "$LAB_DIR/$f" ] || { echo "$f is not executable"; return 1; }
  done
}

@test "lab scripts are shellcheck clean" {
  command -v shellcheck >/dev/null || skip "shellcheck not installed"
  run shellcheck -x "$LAB_DIR/up.sh" "$LAB_DIR/down.sh" "$LAB_DIR/kubeadm.sh"
  echo "$output"
  [ "$status" -eq 0 ]
}

@test "versions.env defines KIND_NODE_IMAGE and up.sh uses it" {
  grep -Eq '^KIND_NODE_IMAGE=kindest/node:v[0-9]+\.[0-9]+\.[0-9]+$' "$REPO_ROOT/labs/versions.env"
  grep -q 'labs/versions.env' "$LAB_DIR/up.sh"
  grep -q -- '--image "\$KIND_NODE_IMAGE"' "$LAB_DIR/up.sh"
}

@test "kind config has 1 control plane and 2 workers" {
  [ "$(grep -c -- '- role: control-plane' "$CONFIG")" -eq 1 ]
  [ "$(grep -c -- '- role: worker' "$CONFIG")" -eq 2 ]
}

@test "kind config maps 8081 and 8444 so it does not clash with the cka cluster" {
  grep -q 'hostPort: 8081' "$CONFIG"
  grep -q 'hostPort: 8444' "$CONFIG"
  grep -q 'ingress-ready=true' "$CONFIG"
}

@test "every relative hostPath in kind config exists or is created by up.sh" {
  paths=$(grep -E '^[[:space:]]+- hostPath: \./' "$CONFIG" | awk '{print $3}')
  [ -n "$paths" ]
  for p in $paths; do
    if [ "$p" = "./audit-logs" ]; then
      grep -q 'mkdir -p "\$LAB_DIR/audit-logs"' "$LAB_DIR/up.sh"
    else
      [ -f "$LAB_DIR/$p" ] || { echo "missing $p"; return 1; }
    fi
  done
}

@test "apiserver flags point at the mounted container paths" {
  grep -q 'audit-policy-file: /etc/kubernetes/policies/audit-policy.yaml' "$CONFIG"
  grep -q 'containerPath: /etc/kubernetes/policies/audit-policy.yaml' "$CONFIG"
  grep -q 'admission-control-config-file: /etc/kubernetes/policies/admission-config.yaml' "$CONFIG"
  grep -q 'containerPath: /etc/kubernetes/policies/admission-config.yaml' "$CONFIG"
  grep -q 'audit-log-path: /var/log/kubernetes/audit/audit.log' "$CONFIG"
  grep -q 'containerPath: /var/log/kubernetes/audit' "$CONFIG"
}

@test "audit policy and admission config have the expected kinds" {
  grep -q '^apiVersion: audit.k8s.io/v1' "$LAB_DIR/audit-policy.yaml"
  grep -q '^kind: Policy' "$LAB_DIR/audit-policy.yaml"
  grep -q '^kind: AdmissionConfiguration' "$LAB_DIR/admission-config.yaml"
  grep -q 'name: PodSecurity' "$LAB_DIR/admission-config.yaml"
}

@test "every CKS scenario has the five files, executable scripts and the README header" {
  count=0
  for dir in "$REPO_ROOT"/cks/*/[0-9][0-9]-*/; do
    count=$((count + 1))
    for f in README.md setup.sh verify.sh solution.sh reset.sh; do
      [ -f "$dir$f" ] || { echo "missing $dir$f"; return 1; }
    done
    for f in setup.sh verify.sh solution.sh reset.sh; do
      [ -x "$dir$f" ] || { echo "not executable $dir$f"; return 1; }
    done
    head -3 "$dir/README.md" | grep -q '^Lab: ' || { echo "no Lab line in $dir"; return 1; }
    grep -q '^Status: not run' "$dir/README.md" || grep -q '^Status: run ' "$dir/README.md" || { echo "no Status in $dir"; return 1; }
  done
  [ "$count" -ge 24 ]
}

@test "CKS scenario scripts are shellcheck clean" {
  command -v shellcheck >/dev/null || skip "shellcheck not installed"
  run bash -c "shellcheck -x '$REPO_ROOT'/cks/*/[0-9][0-9]-*/*.sh"
  echo "$output"
  [ "$status" -eq 0 ]
}

@test "no latest image tags in CKS content" {
  run grep -RInE 'image: *[^ ]+:latest|--image=[^ ]+:latest' "$REPO_ROOT/cks"
  [ "$status" -ne 0 ]
}

@test "live: cluster cks exists" {
  live_only
  kind get clusters | grep -qx cks
}

@test "live: all three nodes are Ready" {
  live_only
  run kubectl --context kind-cks get nodes --no-headers
  [ "$status" -eq 0 ]
  [ "$(echo "$output" | grep -c ' Ready ')" -eq 3 ]
}

@test "live: audit log is being written inside the control plane container" {
  live_only
  kubectl --context kind-cks get ns >/dev/null
  run docker exec cks-control-plane ls /var/log/kubernetes/audit
  [ "$status" -eq 0 ]
  echo "$output" | grep -q 'audit.log'
  docker exec cks-control-plane sh -c 'test -s /var/log/kubernetes/audit/audit.log'
}

@test "live: apiserver runs with the admission config file" {
  live_only
  docker exec cks-control-plane grep -q 'admission-control-config-file=/etc/kubernetes/policies/admission-config.yaml' /etc/kubernetes/manifests/kube-apiserver.yaml
}
