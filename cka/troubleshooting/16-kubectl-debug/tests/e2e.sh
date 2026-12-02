#!/usr/bin/env bash
# End to end for the kubectl debug lab on the M1: make sure kind cluster cka exists, run integration, then functional. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
kind get clusters | grep -qx cka || "$ROOT/labs/lab-up.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: kubectl debug lab end to end"
