#!/usr/bin/env bash
# End to end for B87 on the M1: integration, then the calibration against a real pull (needs IMAGE and MANIFEST, see functional.sh).
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: image pull model end to end"
