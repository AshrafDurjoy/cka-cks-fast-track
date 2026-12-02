#!/usr/bin/env bash
# Integration and functional for B68: for every cause and several seeds, generate a scenario, solve it
# with solve.sh, and grade it; all must pass. Also checks hunt.sh prints the card and the unit suite
# passes. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
n=0
for cause in disk_full oom_kill clock_skew dns_timeout cert_expired pool_exhausted; do
  for seed in 1 2 3; do
    d="$W/$cause-$seed"
    python3 "$HERE/gen.py" "$d" --seed "$seed" --cause "$cause" --lines 6000 >/dev/null
    read -r got first <<<"$("$HERE/solve.sh" "$d")"
    python3 "$HERE/grade.py" "$d" --cause "$got" --first-seen "$first" >/dev/null || fail "$cause seed $seed: solved as $got $first"
    n=$((n + 1))
  done
done
KIROCREW_SCRATCH="$W" "$HERE/hunt.sh" 99 | grep -q "LOG HUNT (seed 99)" || fail "hunt.sh card"
python3 "$HERE/tests/test_loghunt.py" >/dev/null 2>&1 || fail "unit tests"
echo "PASS: $n scenarios solved and graded; card and unit tests fine"
