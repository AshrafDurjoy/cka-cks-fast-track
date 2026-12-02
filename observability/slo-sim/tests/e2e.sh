#!/usr/bin/env bash
# End to end for B77 on the M1: integration, then the functional test on an existing kube-prometheus-stack. Not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: SLO burn-rate rules end to end"
