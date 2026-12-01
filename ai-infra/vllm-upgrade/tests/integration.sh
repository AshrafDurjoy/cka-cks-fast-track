#!/usr/bin/env bash
# Integration for B61: compat CLI on ok and blocked cases, the gate on fixture numbers, all suites,
# YAML parse, runbook steps present. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
cd "$HERE"
python3 compat.py vllm-0.33.0 --driver 580 --gpu hopper | grep -q '^OK (native)' || fail "native case"
python3 compat.py vllm-0.33.0 --driver 550 --gpu hopper | grep -q 'cuda-compat-13-0' || fail "forward case"
if python3 compat.py vllm-0.6.4 --driver 600 --gpu blackwell >/dev/null; then fail "blackwell on CUDA 12.4 passed"; fi
python3 - <<'PY' || fail "gate fixture"
import gate
old = {"requests": 1000, "p95_ms": 800, "eval_score": 82.0, "error_rate": 0.002}
slow = dict(old, p95_ms=1000)
r = gate.rollout(old, {5: dict(old), 25: slow})
assert (r["final"], r["at"]) == ("rollback", 25), r
PY
python3 tests/test_upgrade.py >/dev/null 2>&1 || fail "upgrade tests"
timeout 90 python3 -W ignore tests/test_rollout.py >/dev/null 2>&1 || fail "rollout tests"
python3 -c "import yaml; [list(yaml.safe_load_all(open(p))) for p in ('rollout.yaml', 'cpu-demo/rollout.yaml', 'compat.yaml')]" || fail "YAML"
for s in "Before (pre-flight)" "During" "Rollback"; do grep -q "## $s" upgrade-runbook.md || fail "runbook lost: $s"; done
echo "PASS: compatibility, gate, manifests and runbook agree"
