#!/usr/bin/env bash
# Run one scenario end to end, or every scenario under some roots. Used by CI and on the M1. Status: not run.
#   scripts/run-scenario.sh cka/troubleshooting/06-crashloop-bad-command
#   scripts/run-scenario.sh --all cka/workloads cka/storage
# Order: reset, setup, verify must FAIL, solution, verify must PASS, reset.
# A scenario with a SKIP-CI file is skipped; the file's first line is the reason.
# Bash 3.2 safe.
set -uo pipefail

PRE_VERIFY_TIMEOUT="${PRE_VERIFY_TIMEOUT:-5}"

run_one() {
  local d="$1" s
  if [ -f "$d/SKIP-CI" ]; then
    echo "SKIP $d: $(head -1 "$d/SKIP-CI")"
    return 2
  fi
  for s in setup solution verify reset; do
    [ -x "$d/$s.sh" ] || [ -f "$d/$s.sh" ] || { echo "FAIL $d: missing $s.sh"; return 1; }
  done
  bash "$d/reset.sh" >/dev/null 2>&1 || true
  bash "$d/setup.sh" > "$d/.ci-setup.log" 2>&1 || { echo "FAIL $d: setup (see $d/.ci-setup.log)"; return 1; }
  if VERIFY_TIMEOUT="$PRE_VERIFY_TIMEOUT" bash "$d/verify.sh" >/dev/null 2>&1; then
    echo "FAIL $d: verify passes before the solution, so it does not test the fix"
    bash "$d/reset.sh" >/dev/null 2>&1 || true
    return 1
  fi
  bash "$d/solution.sh" > "$d/.ci-solution.log" 2>&1 || { echo "FAIL $d: solution (see $d/.ci-solution.log)"; bash "$d/reset.sh" >/dev/null 2>&1; return 1; }
  if ! bash "$d/verify.sh" > "$d/.ci-verify.log" 2>&1; then
    echo "FAIL $d: verify after solution (see $d/.ci-verify.log)"
    bash "$d/reset.sh" >/dev/null 2>&1 || true
    return 1
  fi
  bash "$d/reset.sh" >/dev/null 2>&1 || true
  rm -f "$d"/.ci-*.log
  echo "PASS $d"
  return 0
}

if [ "${1:-}" = "--all" ]; then
  shift
  pass=0 fail=0 skip=0
  for root in "$@"; do
    for d in "$root"/[0-9][0-9]-*/; do
      [ -d "$d" ] || continue
      run_one "${d%/}"
      case $? in 0) pass=$((pass + 1)) ;; 2) skip=$((skip + 1)) ;; *) fail=$((fail + 1)) ;; esac
    done
  done
  echo "$pass passed, $fail failed, $skip skipped"
  [ "$fail" -eq 0 ]
  exit $?
fi

[ -n "${1:-}" ] || { sed -n '2,7p' "$0"; exit 2; }
run_one "${1%/}"
rc=$?
[ "$rc" -eq 2 ] && exit 0
exit "$rc"
