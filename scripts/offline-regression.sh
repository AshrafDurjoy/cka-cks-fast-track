#!/usr/bin/env bash
# Run every test that works without a cluster, a registry or a GPU, and print one summary. Status: run on the work Mac (see
# docs/test-strategy.md for the six levels). Cluster-only integration scripts are listed in scripts/offline-skip.txt with the reason.
#   scripts/offline-regression.sh            run everything
#   scripts/offline-regression.sh --list     print what would run
# Exit 0 only when nothing that ran failed. A skipped script is not a pass: the summary says how many were skipped.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
LIST=0
[[ "${1:-}" == "--list" ]] && LIST=1
SKIP_FILE="$ROOT/scripts/offline-skip.txt"
pass=0 fail=0 skip=0
failed=()

skipped() { [[ -f "$SKIP_FILE" ]] && grep -v '^#' "$SKIP_FILE" | cut -d'|' -f1 | grep -qx "$1"; }

run() { # run <label> <command...>
  local label=$1
  shift
  if ((LIST)); then echo "would run: $label"; return 0; fi
  if timeout "${TEST_TIMEOUT:-180}" "$@" >/dev/null 2>&1; then pass=$((pass + 1)); else fail=$((fail + 1)); failed+=("$label"); fi
}

# 1. suites that need unittest discovery with a top-level directory (as their READMEs say)
run "unittest coding/tests" python3 -m unittest discover -s coding/tests -t .
run "unittest tools/python/tests" python3 -m unittest discover -s tools/python/tests -t .
run "unittest tools/tests" python3 -m unittest discover -s tools/tests -t .
run "unittest gitops/tests" python3 -m unittest discover -s gitops/tests -t .
run "unittest distsys/tests" python3 -m unittest discover -s distsys/tests -t distsys

# 2. test files that put their own folder on the path and run directly from the repo root
while IFS= read -r f; do
  case "$f" in
    ./coding/tests/* | ./distsys/tests/* | ./tools/python/tests/* | ./tools/tests/* | ./gitops/tests/*) continue ;;
    ./ui/tests/test_app.py) continue ;; # needs streamlit; run with `make ui-test`, a skip here would count as a pass
  esac
  run "python3 ${f#./}" python3 "$f"
done < <(find . -path ./.git -prune -o -name 'test_*.py' -print | sort)

# 3. integration scripts, minus the ones that need a cluster or a signed image
while IFS= read -r f; do
  rel="${f#./}"
  if skipped "$rel"; then
    skip=$((skip + 1))
    ((LIST)) && echo "skipped: $rel"
    continue
  fi
  run "bash $rel" bash "$f"
done < <(find . -path ./.git -prune -o -name integration.sh -print | sort)

find . -name __pycache__ -type d -prune -exec rm -r {} + 2>/dev/null || true
((LIST)) && exit 0
echo "offline regression: $pass passed, $fail failed, $skip skipped (cluster-only, see scripts/offline-skip.txt)"
i=0
while ((i < ${#failed[@]})); do
  echo "FAILED: ${failed[$i]}"
  i=$((i + 1))
done
((fail == 0))
