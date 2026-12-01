#!/usr/bin/env bash
# Integration for B55: unit suites, both CLIs end to end, YAML parse. No cluster. Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find tools gpu -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT

python3 -m unittest tools.python.tests.test_allreduce >/dev/null 2>&1 || fail "allreduce tests"
python3 gpu/networking/tests/test_topology.py >/dev/null 2>&1 || fail "topology tests"
python3 gpu/networking/tests/test_manifests.py >/dev/null 2>&1 || fail "manifest tests"
out="$(python3 -m tools.python.allreduce --gb 2 --ranks 64 --link-gbps 50 --slow-gbps 5)"
[[ "$out" == *"step slowdown x"* ]] || fail "allreduce CLI: $out"
echo '{"r0": "gpu-a1", "r1": "gpu-b1"}' > "$W/bad.json"
echo '{"r0": "gpu-a1", "r1": "gpu-a2"}' > "$W/good.json"
python3 gpu/networking/topology_check.py "$W/good.json" gpu/networking/fake-nodes.json --same-rack >/dev/null || fail "good placement flagged"
if python3 gpu/networking/topology_check.py "$W/bad.json" gpu/networking/fake-nodes.json --same-rack >/dev/null; then
  fail "cross-rack placement not flagged"
fi
echo "PASS: all-reduce model, placement checker and manifests agree"
