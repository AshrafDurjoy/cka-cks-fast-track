#!/usr/bin/env bash
# Removes the scenario files on k8s-cp. A renewed certificate is harmless and stays. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
"$HERE/../../../labs/kubeadm/ssh.sh" k8s-cp -- rm -f /root/cka-ca-04.before /root/cert-expiry.txt
