#!/usr/bin/env bash
# End to end for B82 on the M1: make sure kind cluster cka and the dnsutils pod exist, run integration, then functional. Not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
kind get clusters | grep -qx cka || "$ROOT/labs/lab-up.sh"
kubectl --context kind-cka -n cka-net-11 get pod dnsutils >/dev/null 2>&1 || "$ROOT/cka/networking/11-coredns-stub-domain/setup.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: DNS fan-out end to end"
