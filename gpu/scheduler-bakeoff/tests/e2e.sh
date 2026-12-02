#!/usr/bin/env bash
# End to end on the M1: a kind cluster "bakeoff", then for each arm (ARMS, default "kueue volcano kai")
# install it, run the same seeded trace, collect cluster metrics, and print one comparison table next to
# the simulator baseline. Arms are installed one per fresh cluster so they do not fight over pods.
# Needs network and about 4 GB; versions must be pinned (see install-arm.sh). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ARMS="${ARMS:-kueue volcano kai}"
JOBS="${JOBS:-60}"; SEED="${SEED:-1}"
OUT="${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}"
export KUBE_CONTEXT=kind-bakeoff
for arm in $ARMS; do
  kind delete cluster --name bakeoff >/dev/null 2>&1 || true
  kind create cluster --name bakeoff >/dev/null
  "$HERE/install-arm.sh" "$arm"
  "$HERE/run-arm.sh" "$arm" "$JOBS" "$SEED" 16
done
kind delete cluster --name bakeoff >/dev/null 2>&1 || true
echo
echo "| arm | jobs | scheduled | wait p50 s | wait p95 s |"
echo "| --- | --- | --- | --- | --- |"
for arm in $ARMS; do
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(f\"| {d['arm']} | {d['jobs']} | {d['scheduled']} | {d['wait_p50_s']} | {d['wait_p95_s']} |\")" \
    "$OUT/bakeoff-$arm-$SEED/cluster.json"
done
echo "Simulator baseline (same trace):"
cat "$OUT/bakeoff-$(echo "$ARMS" | cut -d' ' -f1)-$SEED/sim.jsonl"
