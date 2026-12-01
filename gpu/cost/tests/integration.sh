#!/usr/bin/env bash
# Integration for B63: CLI and memo on fake demand, the B60 export chained through usage_to_demand into
# commit.py, all suites. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
PRICES=(--committed 1.5 --on-demand 4.0 --spot 1.2)

out="$(python3 "$HERE/commit.py" "$HERE/fake-demand.json" "${PRICES[@]}" --spot-share 0.3 --memo "$W/memo.md")"
grep -q '^break-even utilisation 38%' <<<"$out" || fail "break-even line: $out"
grep -q 'if on-demand drops 40%: regret' <<<"$out" || fail "regret lines missing"
grep -q '^## Risk: prices fall after we commit' "$W/memo.md" || fail "memo not written"

python3 "$ROOT/finops/gpu-idle/fake/make_samples.py" > "$W/samples.json"
python3 "$HERE/usage_to_demand.py" "$W/samples.json" > "$W/used.json"
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); assert d and all(isinstance(x,int) for x in d), d" "$W/used.json" \
  || fail "usage_to_demand output"
python3 "$HERE/commit.py" "$W/used.json" "${PRICES[@]}" | grep -q '^break-even' || fail "chain into commit.py"

python3 "$HERE/tests/test_commit.py" >/dev/null 2>&1 || fail "commit tests"
python3 "$HERE/tests/test_memo.py" >/dev/null 2>&1 || fail "memo tests"
echo "PASS: calculator, memo and the B60 to B63 chain"
