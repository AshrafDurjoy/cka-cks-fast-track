#!/usr/bin/env bash
# End to end for B83 on the M1: integration, then functional against the kubeadm lab. Needs labs/kubeadm/up.sh to have run
# (two Lima VMs, about 8 GiB). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: certificate watch end to end"
