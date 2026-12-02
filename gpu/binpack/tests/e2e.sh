#!/usr/bin/env bash
# End-to-end test: unit tests, then the whole scenario on kind (break, prove broken, fix, prove fixed, reset),
# then the simulator report for the README. Needs kind-cka. Status: not run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"

python3 "$ROOT/gpu/binpack/tests/test_sim.py"
python3 "$ROOT/gpu/binpack/tests/test_config.py"
"$ROOT/gpu/binpack/tests/integration.sh"
"$ROOT/scripts/run-scenario.sh" "$ROOT/gpu/binpack/01-fragmentation"
python3 "$ROOT/gpu/binpack/sim.py" --nodes 2 --gpus 8 --jobs 4,4,8
echo "e2e: PASS"
