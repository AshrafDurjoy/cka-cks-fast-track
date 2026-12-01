#!/usr/bin/env bash
# Integration check for the B51 interview pack: the practice loop works end to end on the new problem.
# Blank gpu_scheduler, confirm its tests now fail (the blank really is blank), confirm the worked solution
# passes, run the sizing calculator CLI. Runs on any laptop with Python 3. Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }

python3 -m unittest coding.tests.test_gpu_scheduler >/dev/null 2>&1 || fail "worked solution does not pass"
python3 coding/blank.py gpu_scheduler >/dev/null
if CODING_PRACTICE=1 python3 -m unittest coding.tests.test_gpu_scheduler >/dev/null 2>&1; then
  fail "blank copy passes its tests: blank.py did not remove the bodies"
fi
python3 -m unittest tools.python.tests.test_sizing >/dev/null 2>&1 || fail "sizing tests fail"
out="$(python3 -m tools.python.sizing --decode-tps 40 --concurrent 32 --context 4096)"
[[ "$out" == *"'gpus': 2"* ]] || fail "sizing CLI did not return the 2-GPU plan: $out"
echo "PASS: practice loop and sizing CLI work"
