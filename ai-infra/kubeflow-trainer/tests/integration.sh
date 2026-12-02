#!/usr/bin/env bash
# Integration for B69: checker CLI on the lab files (note, exit 0) and on a copy without the queue label
# (deadlock risk, exit 1); unit suite; YAML parse; install guard. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
out="$(python3 "$HERE/check_trainjob.py" "$HERE/trainjob.yaml" "$HERE/quota.yaml")" || fail "lab files should pass with a note: $out"
grep -q '^note: workers fit' <<<"$out" || fail "expected the gang note: $out"
grep -v 'kueue.x-k8s.io/queue-name' "$HERE/trainjob.yaml" | sed 's/^  labels:$/  labels: {}/' > "$W/no-queue.yaml"
if python3 "$HERE/check_trainjob.py" "$W/no-queue.yaml" "$HERE/quota.yaml" >"$W/out" 2>&1; then fail "no-queue job passed"; fi
grep -q '^deadlock risk' "$W/out" || fail "expected deadlock risk: $(cat "$W/out")"
python3 "$HERE/tests/test_trainjob.py" >/dev/null 2>&1 || fail "unit tests"
python3 -c "import yaml,sys; [list(yaml.safe_load_all(open(p))) for p in sys.argv[1:]]" "$HERE"/*.yaml || fail "YAML"
if TRAINER_VERSION="" "$HERE/install.sh" >/dev/null 2>&1; then fail "install ran unpinned"; fi
echo "PASS: checker sees the deadlock only without gang admission; manifests and install guard fine"
