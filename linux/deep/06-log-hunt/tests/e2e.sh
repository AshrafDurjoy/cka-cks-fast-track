#!/usr/bin/env bash
# End to end for B68: the learner's path with a fixed seed: hunt.sh prints the card, the scripted
# solver plays the learner, grade.py accepts the answer, and a wrong answer is rejected. The 20-minute
# limit is the human target; the script only proves the chain. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
card="$(KIROCREW_SCRATCH="$W" "$HERE/hunt.sh" 4242)"
D="$W/log-hunt-4242"
grep -q "Do not open $D/.answer" <<<"$card" || fail "card does not name the scenario dir"
start=$SECONDS
read -r cause first <<<"$("$HERE/solve.sh" "$D")"
python3 "$HERE/grade.py" "$D" --cause "$cause" --first-seen "$first" | grep -q '^PASS' || fail "solver answer rejected"
wrong="disk_full"; [[ "$cause" == disk_full ]] && wrong="oom_kill"
if python3 "$HERE/grade.py" "$D" --cause "$wrong" --first-seen "$first" >/dev/null; then fail "wrong cause accepted"; fi
echo "PASS: card, solve and grade in $((SECONDS - start)) s (human target: 20 minutes)"
