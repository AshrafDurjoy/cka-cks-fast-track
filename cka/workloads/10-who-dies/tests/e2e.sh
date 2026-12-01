#!/usr/bin/env bash
# End to end for B89 on the M1: make sure kind cluster cka exists, run integration, then the real oom_score_adj check. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
kind get clusters | grep -qx cka || "$ROOT/labs/lab-up.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: who dies end to end"
