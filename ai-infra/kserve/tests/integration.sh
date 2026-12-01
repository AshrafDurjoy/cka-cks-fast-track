#!/usr/bin/env bash
# Integration for B57: unit suites, replicas CLI, YAML parse of every manifest, and the install script
# refusing to run unpinned. No cluster. Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find tools ai-infra/kserve -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT

python3 -m unittest tools.python.tests.test_replicas >/dev/null 2>&1 || fail "replicas tests"
python3 ai-infra/kserve/tests/test_manifests.py >/dev/null 2>&1 || fail "manifest tests"
[[ "$(python3 -m tools.python.replicas --rate 20 --latency 1.5 --per-replica 8)" == *"replicas 6"* ]] || fail "replicas CLI"
python3 -c "import yaml,glob; [list(yaml.safe_load_all(open(p))) for p in glob.glob('ai-infra/kserve/*.yaml')]" || fail "YAML"
if KUBE_CONTEXT=none ai-infra/kserve/install.sh >/dev/null 2>&1; then
  fail "install.sh ran with unpinned versions"
fi
echo "PASS: calculator, manifests and install guard check out"
