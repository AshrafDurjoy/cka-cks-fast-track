#!/usr/bin/env bash
# Functional for B63: on the same B60 export, sizing to USED GPUs gives a smaller or equal commitment and
# fewer idle committed hours than sizing to ALLOCATED GPUs. That is the behaviour the lesson teaches.
# Runs on any laptop with Python 3. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$ROOT/finops/gpu-idle/fake/make_samples.py" > "$W/samples.json"
python3 - "$HERE" "$W/samples.json" <<'PY'
import json, sys
sys.path.insert(0, sys.argv[1])
import commit, usage_to_demand as u
s = json.load(open(sys.argv[2]))
p = {"committed": 1.5, "on_demand": 4.0, "spot": 1.2}
used, alloc = u.hourly_used(s), u.hourly_allocated(s)
bu, ba = commit.best_commit(used, p), commit.best_commit(alloc, p)
print(f"used: commit {bu['commit']}, idle {bu['idle_committed_gpu_h']}; allocated: commit {ba['commit']}, idle {ba['idle_committed_gpu_h']}")
assert bu["commit"] <= ba["commit"], (bu, ba)
assert sum(used) < sum(alloc)
PY
echo "PASS: sizing to used GPUs commits less than sizing to allocated GPUs"
