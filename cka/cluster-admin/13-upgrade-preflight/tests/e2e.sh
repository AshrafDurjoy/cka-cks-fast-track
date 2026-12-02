#!/usr/bin/env bash
# End to end for B85 on the M1: integration, then functional against the kubeadm lab (two Lima VMs, about 8 GiB; run
# labs/kubeadm/up.sh first). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: upgrade preflight end to end"
