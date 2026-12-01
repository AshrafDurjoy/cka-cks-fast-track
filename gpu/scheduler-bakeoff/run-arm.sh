#!/usr/bin/env bash
# Run one arm: create the kwok fleet, submit the replayed trace at its (sped-up) arrival times, wait for
# completion or a timeout, and write the cluster metrics plus the simulator baseline side by side.
# Status: not run (needs install-arm.sh first).
#   ./run-arm.sh kueue [jobs] [seed] [nodes]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ARM="${1:?arm}"; JOBS="${2:-60}"; SEED="${3:-1}"; NODES="${4:-16}"
CTX="${KUBE_CONTEXT:-kind-bakeoff}"
SPEED="${SPEEDUP:-60}"
OUT="${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/bakeoff-$ARM-$SEED"
mkdir -p "$OUT"
k() { kubectl --context "$CTX" "$@"; }

python3 "$HERE/kwok_nodes.py" --nodes "$NODES" | k apply -f - >/dev/null
python3 "$HERE/trace.py" --jobs "$JOBS" --seed "$SEED" > "$OUT/trace.json"
python3 "$HERE/replay.py" "$OUT/trace.json" --arm "$ARM" --speedup "$SPEED" > "$OUT/jobs.yaml"
python3 "$HERE/sim.py" "$OUT/trace.json" --nodes "$NODES" > "$OUT/sim.jsonl"

# submit each Job at arrive/speedup seconds after start (PodGroups go first with their Job)
python3 - "$OUT/jobs.yaml" "$SPEED" <<'PY' | while IFS=$'\t' read -r delay file; do
import sys, yaml, os
docs = [d for d in yaml.safe_load_all(open(sys.argv[1])) if d]
speed = float(sys.argv[2]); out = os.path.dirname(sys.argv[1]); pending = []
for d in docs:
    pending.append(d)
    if d["kind"] == "Job":
        delay = float(d["metadata"]["annotations"]["bakeoff/arrive-s"]) / speed
        path = os.path.join(out, d["metadata"]["name"] + ".yaml")
        yaml.safe_dump_all(pending, open(path, "w")); pending = []
        print(f"{delay:.1f}\t{path}")
PY
  now="$(python3 -c 'import time; print(time.time())')"
  start="${start:-$now}"
  sleep_for="$(python3 -c "print(max(0, $start + $delay - $now))")"
  sleep "$sleep_for"
  k apply -f "$file" >/dev/null
done
for _ in $(seq 1 120); do
  left="$(k -n bakeoff get jobs -o jsonpath='{range .items[*]}{.status.succeeded}{"\n"}{end}' | grep -vc '^[1-9]' || true)"
  [[ "$left" == 0 ]] && break
  sleep 10
done
k -n bakeoff get pods -o json | python3 "$HERE/metrics.py" "$ARM" > "$OUT/cluster.json"
echo "cluster: $(cat "$OUT/cluster.json")"
echo "simulator baseline:"; cat "$OUT/sim.jsonl"
k delete ns bakeoff --wait=true >/dev/null
k create namespace bakeoff >/dev/null
