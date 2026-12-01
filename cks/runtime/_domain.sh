#!/usr/bin/env bash
# Domain helpers for cks/runtime. Source after lib/common.sh. Status: not run.
# shellcheck disable=SC2034
DOMAIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$DOMAIN_DIR/../.." && pwd)"
# shellcheck source=/dev/null
source "$REPO_ROOT/labs/versions.env"
# shellcheck source=/dev/null
source "$DOMAIN_DIR/versions.env"
KIND_CLUSTER=${KIND_CLUSTER:-cks}
KIND_CP=${KIND_CP:-cks-control-plane}
# Pod Security Admission version label, for example v1.37 from KUBE_VERSION=v1.37.0.
PSA_VERSION="${KUBE_VERSION%.*}"

require_tool() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "ERROR: '$1' is not installed or not on PATH. ${2:-}" >&2
    exit 1
  }
}

# Run a command inside the kind control plane container.
cp_exec() { docker exec "$KIND_CP" "$@"; }
cp_exec_i() { docker exec -i "$KIND_CP" "$@"; }

# Point kubectl and helm at the kubeadm lab instead of kind.
use_kubeadm_lab() {
  export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
  export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
}

# Run a command on a kubeadm lab node: on_node k8s-w1 -- sudo ls
on_node() { "$REPO_ROOT/labs/kubeadm/ssh.sh" "$@"; }

apiserver_running() { [ -n "$(cp_exec crictl ps --name kube-apiserver -q 2>/dev/null)" ]; }
apiserver_stopped() { ! apiserver_running; }

# Wait for the kind API server to answer /readyz.
wait_apiserver() {
  sleep 10
  wait_for 240 kc get --raw=/readyz || fail "API server did not come back. Check: docker exec $KIND_CP crictl ps -a --name kube-apiserver"
}

# Restart the kube-apiserver static pod by moving its manifest out and back.
# Needed when only a file the apiserver reads at startup changed (audit policy, encryption config).
restart_apiserver() {
  cp_exec mv /etc/kubernetes/manifests/kube-apiserver.yaml /etc/kubernetes/kube-apiserver.yaml.parked
  wait_for 90 apiserver_stopped || true
  cp_exec mv /etc/kubernetes/kube-apiserver.yaml.parked /etc/kubernetes/manifests/kube-apiserver.yaml
  wait_apiserver
}

# Run a command with a pseudo terminal so Falco sees proc.tty != 0.
# util-linux script (Linux) takes -c "<string>"; BSD script (macOS) takes the command as arguments.
with_tty() {
  if script --version >/dev/null 2>&1; then
    script -qec "$*" /dev/null
  else
    script -q /dev/null "$@"
  fi
}
