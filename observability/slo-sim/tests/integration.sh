#!/usr/bin/env bash
# Integration for B77: unit suites, generate rules from the command line, convert and (when promtool is installed) check
# them, run all three scenarios, and compare the generated page thresholds with the hand-written demo-web rule. No cluster.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/slo.XXXXXX")"
trap 'rm -rf "$SCRATCH"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_slo_math.py" >/dev/null 2>&1 || fail "maths tests"
python3 "$HERE/tests/test_gen_rules.py" >/dev/null 2>&1 || fail "generator tests"

python3 "$HERE/gen_rules.py" --name demo_web --slo 0.995 --period-days 28 \
  --errors 'sum(rate(nginx_ingress_controller_requests{exported_namespace="demo-web",status=~"5.."}[{w}]))' \
  --total 'sum(rate(nginx_ingress_controller_requests{exported_namespace="demo-web"}[{w}]))' \
  --runbook observability/runbooks/demo-web-slo.md > "$SCRATCH/rule.yaml" || fail "generator"
grep -q '14.4 \* 0.005' "$SCRATCH/rule.yaml" || fail "fast threshold missing"
grep -q '14.4 \* 0.005' "$ROOT/observability/rules/slo-demo-web.yaml" || fail "hand-written rule changed"
grep -q 'nginx_ingress_controller_requests' "$SCRATCH/rule.yaml" || fail "query not carried through"
python3 "$HERE/to_promtool.py" < "$SCRATCH/rule.yaml" > "$SCRATCH/plain.yaml" || fail "conversion"
if command -v promtool >/dev/null 2>&1; then
  promtool check rules "$SCRATCH/plain.yaml" >/dev/null || fail "promtool rejected the generated rules"
  echo "promtool check: ran"
else
  echo "promtool check: skipped (promtool not installed)"
fi

for s in outage leak blip; do python3 "$HERE/sim.py" "$s" > "$SCRATCH/$s.txt" || fail "sim $s"; done
grep -q 'page 14.4x (1h and 5m): fires at minute 30' "$SCRATCH/outage.txt" || fail "outage should page at once"
grep -q 'page 14.4x (1h and 5m): never fires' "$SCRATCH/leak.txt" || fail "leak should miss the fast tier"
grep -q 'ticket 1x' "$SCRATCH/blip.txt" || fail "blip report incomplete"
if python3 "$HERE/sim.py" meteor >/dev/null 2>&1; then fail "unknown scenario accepted"; fi
echo "PASS: generator, converter, scenarios and the demo-web comparison agree"
