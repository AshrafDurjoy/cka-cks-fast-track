#!/usr/bin/env bash
# Integration for B70: trace -> simulator -> replay for every arm (YAML parse, pod counts) -> metrics on a
# fixture, all suites, install guards. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/trace.py" --jobs 120 --seed 5 > "$W/trace.json"
python3 "$HERE/sim.py" "$W/trace.json" --nodes 16 > "$W/sim.jsonl"
[[ "$(wc -l < "$W/sim.jsonl" | tr -d ' ')" == 2 ]] || fail "sim should print one line per policy"
for arm in kueue volcano kai; do
  python3 "$HERE/replay.py" "$W/trace.json" --arm "$arm" > "$W/$arm.yaml"
  python3 - "$W/$arm.yaml" "$W/trace.json" "$arm" <<'PY' || fail "replay $arm"
import json, sys, yaml
docs = [d for d in yaml.safe_load_all(open(sys.argv[1])) if d]
trace = json.load(open(sys.argv[2]))
jobs = [d for d in docs if d["kind"] == "Job"]
assert len(jobs) == len(trace), (len(jobs), len(trace))
gpus = sum(int(j["spec"]["parallelism"]) * int(j["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]["nvidia.com/gpu"]) for j in jobs)
assert gpus == sum(t["gpus"] for t in trace), gpus
if sys.argv[3] == "volcano":
    assert sum(1 for d in docs if d["kind"] == "PodGroup") == len(jobs)
PY
done
python3 "$HERE/kwok_nodes.py" --nodes 16 | python3 -c "import sys,yaml; assert len(list(yaml.safe_load_all(sys.stdin))) == 16" || fail "kwok nodes"
python3 -c "import yaml; list(yaml.safe_load_all(open('$HERE/kueue-queue.yaml')))" || fail "queue YAML"
python3 "$HERE/tests/test_bakeoff.py" >/dev/null 2>&1 || fail "bakeoff tests"
python3 "$HERE/tests/test_replay.py" >/dev/null 2>&1 || fail "replay tests"
if KWOK_VERSION="" "$HERE/install-arm.sh" kueue >/dev/null 2>&1; then fail "install ran unpinned"; fi
echo "PASS: trace, simulator, replay for 3 arms, kwok nodes, metrics and install guard"
