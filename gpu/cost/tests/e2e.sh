#!/usr/bin/env bash
# End to end for B60 plus B63: run the idle-GPU integration (export, report, plan), then the B63
# integration and functional checks on that export, then write a memo to the scratch folder for review.
# No cluster needed. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
"$ROOT/finops/gpu-idle/tests/integration.sh"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
OUT="${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/gpu-capacity-memo.md"
python3 "$HERE/commit.py" "$HERE/fake-demand.json" --committed 1.5 --on-demand 4.0 --spot 1.2 --spot-share 0.3 \
  --title "Example team" --memo "$OUT" >/dev/null
find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true
echo "PASS: idle report to capacity memo end to end; memo at $OUT"
