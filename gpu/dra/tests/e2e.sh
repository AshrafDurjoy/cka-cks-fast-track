#!/usr/bin/env bash
# End to end: manifest tests, install the example driver, apply all objects, functional verify, clean up.
# Status: not run. Set VERSION for install.sh.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
k() { kubectl --context "${KUBE_CONTEXT:-kind-cka}" "$@"; }

python3 "$HERE/tests/test_manifests.py"
"$HERE/install.sh"
k apply -f "$HERE/deviceclass.yaml" 2>/dev/null || true   # the driver may already create it
"$HERE/tests/integration.sh"
k apply -f "$HERE/shared-gpu.yaml"
"$HERE/verify.sh"
[[ "${KEEP:-0}" == "1" ]] || k delete ns gpu-dra-01 --wait=false
echo "e2e: PASS"
