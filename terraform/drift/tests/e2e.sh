#!/usr/bin/env bash
# End to end for B76: integration, then the functional lab. Needs terraform and network once. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
echo "PASS: drift detection end to end"
