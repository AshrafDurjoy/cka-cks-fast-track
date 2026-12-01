#!/usr/bin/env bash
# Functional for B79: the learner's loop, with no cluster. setup, verify must fail, solution, verify must pass, and a lazy fix
# (turn auto-sync off) must be refused. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap '"$HERE/reset.sh" >/dev/null 2>&1 || true' EXIT
"$HERE/setup.sh" >/dev/null
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify passed on the broken tree"; fi

# lazy fix 1: delete the problem files instead of fixing them
rm "$HERE/lab/manifests/migrate-job.yaml" "$HERE/lab/manifests/notify.yaml"
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify accepted a tree with the migration deleted"; fi

"$HERE/setup.sh" >/dev/null
# lazy fix 2: remove auto-sync altogether
python3 - "$HERE/lab/apps/shop.yaml" <<'PY'
import sys, yaml
p = sys.argv[1]
d = yaml.safe_load(open(p))
d["spec"]["syncPolicy"] = {}
yaml.safe_dump(d, open(p, "w"))
PY
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify accepted a tree with auto-sync removed"; fi

"$HERE/solution.sh" >/dev/null
"$HERE/verify.sh" >/dev/null || fail "verify failed on the fixed tree"
echo "PASS: broken fails, lazy fixes are refused, the real fix passes"
