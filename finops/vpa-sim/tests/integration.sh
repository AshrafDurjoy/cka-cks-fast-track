#!/usr/bin/env bash
# Integration: run the command line on the fixture and check the output shape.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$(python3 "$here/vpa_sim.py" "$here/fixtures/steady.json")"
fail=0
check() { if ! python3 -c "import json,sys; d=json.loads(sys.argv[1]); assert $2" "$out"; then echo "FAIL: $3"; fail=1; else echo "ok: $3"; fi; }
check "cpu_lower_milli<=cpu_target_milli<=cpu_upper_milli" 'd["cpu_lower_milli"]<=d["cpu_target_milli"]<=d["cpu_upper_milli"]' "cpu bounds in order"
check "mem_lower<=target<=upper" 'd["mem_lower_bytes"]<=d["mem_target_bytes"]<=d["mem_upper_bytes"]' "memory bounds in order"
check "one spike barely moves the target" 'd["cpu_target_milli"]<1000' "p90 ignores the single 2000m spike"
check "memory floor" 'd["mem_target_bytes"]>=250000000' "250 MB floor holds"
if python3 "$here/vpa_sim.py" /nonexistent >/dev/null 2>&1; then echo "FAIL: missing file should error"; fail=1; else echo "ok: missing file errors"; fi
exit "$fail"
