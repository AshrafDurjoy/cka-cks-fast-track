#!/usr/bin/env bash
# Integration for B90: unit suite, then the command line on the three scenarios with the numbers worked out in the README, and refusal of bad
# input. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_hpa_sim.py" >/dev/null 2>&1 || fail "unit tests"
cd "$HERE"

osc="$(python3 hpa_sim.py oscillate)"
grep -q 'scale-down window 0 s: 31 scale events, 29 flaps, min 4 max 8 replicas, 3.0 replica-hours' <<<"$osc" || fail "oscillate with no window changed: $osc"
grep -q 'scale-down window 300 s: 2 scale events, 0 flaps' <<<"$osc" || fail "oscillate with a 300 s window changed"
grep -q 'cuts the flaps from 29 to 0 and costs 1.0 extra replica-hours' <<<"$osc" || fail "advice line changed"

step="$(python3 hpa_sim.py step)"
grep -q 'No flapping to fix in this load.' <<<"$step" || fail "a clean step load should give no flapping advice"
grep -q 'scale-down window 300 s: 3 scale events, 1 flaps, min 2 max 8 replicas, 2.0 replica-hours' <<<"$step" || fail "step with a 300 s window changed"

ramp="$(python3 hpa_sim.py ramp)"
grep -q 'max 12 replicas' <<<"$ramp" || fail "a ramp to 3.5 cores at 60% of 0.5 cores should end at 12 replicas"

if python3 hpa_sim.py oscillate --request-cores 0 >/dev/null 2>&1; then fail "zero CPU request accepted"; fi
if python3 hpa_sim.py oscillate --target 0 >/dev/null 2>&1; then fail "zero target accepted"; fi
if python3 hpa_sim.py nonsense >/dev/null 2>&1; then fail "unknown scenario accepted"; fi
echo "PASS: scenario numbers match, advice appears only where there is flapping, bad input refused"
