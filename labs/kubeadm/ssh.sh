#!/usr/bin/env bash
# Run a command as root on a kubeadm lab node. Status: not run.
# Usage: ssh.sh <node> -- <cmd...>
#   ssh.sh k8s-cp -- systemctl status kubelet
#   ssh.sh k8s-w1 -- bash -s < script.sh      (stdin is passed through)
#   ssh.sh k8s-cp -- bash                      (interactive root shell)
set -euo pipefail

usage() {
  echo "usage: $(basename "$0") <node> -- <cmd...>   (nodes: k8s-cp, k8s-w1)" >&2
  exit 2
}

[[ $# -ge 3 ]] || usage
node=$1
shift
[[ $1 == "--" ]] || usage
shift
[[ $# -ge 1 ]] || usage

# --workdir / stops Lima trying to cd into the host's current directory, which is not mounted.
exec limactl shell --workdir / "$node" sudo "$@"
