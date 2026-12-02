#!/usr/bin/env bash
# End to end for B74 on the M1: create the kind cluster "cilium", install Cilium (needs a pinned version), run the
# integration and functional tests, delete the cluster. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
trap 'kind delete cluster --name cilium >/dev/null 2>&1 || true' EXIT
kind get clusters | grep -qx cilium || kind create cluster --name cilium --config "$HERE/kind-config.yaml"
"$HERE/install.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: Cilium and Hubble lab end to end"
