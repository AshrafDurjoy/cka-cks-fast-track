#!/usr/bin/env bash
# Usage: scenario.sh list | break N | check N | fix N | reset N | selftest
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIR="$ROOT/cka/troubleshooting"
export CLUSTER="${CLUSTER:-cka}"
kubectl config use-context "kind-$CLUSTER" >/dev/null 2>&1 || { echo "No cluster. Run: make lab-up"; exit 1; }
cmd="${1:-list}"; num="${2:-}"
find_dir() { find "$DIR" -maxdepth 1 -type d -name "$1-*" | head -1; }
do_reset() {
  local d="$1" ns
  ns="s$(basename "$d" | cut -d- -f1)"
  kubectl delete ns "$ns" --ignore-not-found --wait=true >/dev/null
  [ -f "$d/reset.sh" ] && bash "$d/reset.sh"
  return 0
}
case "$cmd" in
  list) find "$DIR" -maxdepth 1 -type d -name '[0-9]*' | sort | xargs -n1 basename ;;
  break|check|fix)
    d="$(find_dir "$num")"; [ -n "$d" ] || { echo "No scenario $num"; exit 1; }
    bash "$d/$cmd.sh" ;;
  reset)
    d="$(find_dir "$num")"; [ -n "$d" ] || { echo "No scenario $num"; exit 1; }
    do_reset "$d" ;;
  selftest)
    bad=0
    for d in $(find "$DIR" -maxdepth 1 -type d -name '[0-9]*' | sort); do
      n="$(basename "$d" | cut -d- -f1)"
      do_reset "$d"; bash "$d/break.sh" >/dev/null 2>&1
      if CHECK_TIMEOUT=5 bash "$d/check.sh" >/dev/null 2>&1; then echo "BAD   $n: check passes before fix"; bad=1; fi
      bash "$d/fix.sh" >/dev/null 2>&1
      if bash "$d/check.sh" >/dev/null 2>&1; then echo "OK    $n"; else echo "BAD   $n: check fails after fix"; bad=1; fi
      do_reset "$d"
    done
    exit $bad ;;
  *) echo "Unknown command"; exit 1 ;;
esac
