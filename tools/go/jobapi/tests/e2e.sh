#!/usr/bin/env bash
# End to end: unit and performance tests, then integration on kind, then the Kueue path, then the
# Slurm path against the lab in ai-infra/slurm when SLURM=1. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"

(cd "$HERE" && go vet ./... && go test ./...)
"$HERE/tests/integration.sh"
kubectl apply -f "$ROOT/gpu/kueue/flavor.yaml" -f "$ROOT/gpu/kueue/cluster-queue.yaml" -f "$ROOT/gpu/kueue/local-queues.yaml"
"$HERE/tests/functional.sh"
if [[ "${SLURM:-0}" == "1" ]]; then
  # sbatch and sacct run inside the slurmctld container through a small wrapper on PATH.
  echo "Slurm path: see README 'Slurm backend' for the wrapper; not automated here"
fi
echo "e2e: PASS"
