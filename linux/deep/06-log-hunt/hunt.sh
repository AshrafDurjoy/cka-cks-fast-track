#!/usr/bin/env bash
# Start a timed hunt: generate a scenario into the scratch folder, print the card, start a 20-minute clock.
# Check your answer with grade.py. Status: run on the build laptop.
#   ./hunt.sh [seed]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SEED="${1:-$RANDOM}"
OUT="${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/log-hunt-$SEED"
rm -rf "$OUT"
python3 "$HERE/gen.py" "$OUT" --seed "$SEED" >/dev/null
cat <<EOF
LOG HUNT (seed $SEED) -- 20 minutes, starting $(date -u +%H:%M:%S) UTC
Users reported errors on the API between 10:00 and 11:00 UTC. Logs are in:
  $OUT/{app.log,access.log,kern.log,journal.txt}
Find: (1) the root cause, one of: disk_full oom_kill clock_skew dns_timeout cert_expired pool_exhausted
      (2) when it first appeared (UTC, to the minute)
Do not open $OUT/.answer. When done:
  python3 $HERE/grade.py $OUT --cause <cause> --first-seen <YYYY-MM-DDTHH:MM:SSZ>
EOF
