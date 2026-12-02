#!/usr/bin/env bash
# End to end for B73 on the M1: make sure kind cluster cka exists, run the unit and integration tests, then the
# functional test. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# shellcheck source=../../../lib/resources.sh
source "$ROOT/lib/resources.sh"
require_resources 4000 10 "incident evidence lab" 4096
kind get clusters | grep -qx cka || "$ROOT/labs/lab-up.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: incident evidence end to end"
