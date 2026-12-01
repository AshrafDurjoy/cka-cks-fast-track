#!/usr/bin/env bash
# Integration for B62: placement CLI on good and bad fixtures, unit and manifest tests, YAML parse of the
# MultiKueue files, install guard. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
R=lab.example.com/topology-rack
echo '{"w1": {"lab.example.com/topology-rack": "r1"}, "w2": {"lab.example.com/topology-rack": "r2"}}' > "$W/nodes.json"
echo '[{"name": "a", "node": "w1"}, {"name": "b", "node": "w1"}]' > "$W/good.json"
echo '[{"name": "a", "node": "w1"}, {"name": "b", "node": "w2"}]' > "$W/bad.json"
python3 "$HERE/placement.py" "$W/good.json" "$W/nodes.json" --required "$R" >/dev/null || fail "good placement flagged"
if python3 "$HERE/placement.py" "$W/bad.json" "$W/nodes.json" --required "$R" >/dev/null; then fail "bad placement passed"; fi
python3 "$HERE/tests/test_tas.py" >/dev/null 2>&1 || fail "unit tests"
python3 -c "import yaml,sys; [list(yaml.safe_load_all(open(p))) for p in sys.argv[1:]]" \
  "$HERE/multikueue/manager.yaml" "$HERE/multikueue/worker.yaml" || fail "MultiKueue YAML"
if KUEUE_VERSION="" "$HERE/install.sh" none >/dev/null 2>&1; then fail "install ran unpinned"; fi
echo "PASS: placement checker, TAS manifests, MultiKueue YAML and install guard"
