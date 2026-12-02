#!/usr/bin/env bash
# Integration for B78: unit suite, then the command line on three fixture groups (a leak that hit its limit, a cache heavy group,
# a group slowed by memory.high), a trend check and the refusal of a broken group. No container needed. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_memstat.py" >/dev/null 2>&1 || fail "unit tests"

leak="$(python3 "$HERE/memstat.py" "$HERE/fake/leak")"
grep -q 'close to the limit' <<<"$leak" || fail "leak: no near-limit warning"
grep -q '1 OOM kill happened' <<<"$leak" || fail "leak: OOM kill not reported"

cache="$(python3 "$HERE/memstat.py" "$HERE/fake/cache-heavy")"
grep -q 'not a leak' <<<"$cache" || fail "cache heavy: should say not a leak"
if grep -q 'close to the limit' <<<"$cache"; then fail "cache heavy: wrongly near the limit"; fi

slow="$(python3 "$HERE/memstat.py" "$HERE/fake/throttled")"
grep -q 'slowed by reclaim' <<<"$slow" || fail "throttled: memory.high slowdown not reported"

trend="$(python3 "$HERE/memstat.py" --trend "$HERE/fake/cache-heavy" "$HERE/fake/leak" 60)"
grep -q 'grows' <<<"$trend" || fail "trend output missing"

if python3 "$HERE/memstat.py" "$HERE/fake" >/dev/null 2>&1; then fail "a folder without memory files was accepted"; fi

# the lab scripts must agree with the explainer and with each other
for f in $(cd "$HERE" && python3 -c 'import memstat; print(*memstat.FILES)'); do
  grep -q "$f" "$HERE/snapshot.sh" || fail "snapshot.sh does not copy $f"
done
grep -q 'limits: {memory: 64Mi}' "$HERE/setup.sh" || fail "setup: grower limit changed"
grep -q 'limits: {memory: 256Mi}' "$HERE/solution.sh" || fail "solution: grower limit changed"
grep -q 'limits: {memory: 128Mi}' "$HERE/setup.sh" || fail "setup: filler limit changed"
grep -q 'dd if=/dev/zero' "$HERE/setup.sh" || fail "setup: filler no longer fills the page cache"
grep -q 'lnx-deep-07' "$HERE/reset.sh" || fail "reset namespace"
echo "PASS: three fixture groups read correctly, trend works, broken input refused"
