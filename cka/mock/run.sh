#!/usr/bin/env bash
# Timed mock exam: reset and set up every task, give you 2 hours, then verify and score. Status: not run.
# Usage: cka/mock/run.sh [tasks.tsv] [--pass-mark N]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
TASKS="${1:-$HERE/mock-a.tsv}"
shift || true
RESULTS="$HERE/results.tsv"
LIMIT_SECS="${MOCK_SECONDS:-7200}"

cd "$ROOT"
python3 -m tools.python.mock check "$TASKS"
paths=()
while IFS= read -r line; do paths+=("$line"); done < <(grep -v '^#' "$TASKS" | awk -F'\t' 'NF==3 {print $3}')

echo "Setting up ${#paths[@]} tasks (this takes a few minutes)..."
for p in "${paths[@]}"; do
  "$p/reset.sh" >/dev/null 2>&1 || true
  if ! "$p/setup.sh" > "$HERE/.setup-$(basename "$p").log" 2>&1; then
    echo "setup failed for $p, see $HERE/.setup-$(basename "$p").log" >&2
  fi
done

echo
echo "Tasks (read each README Scenario section only, never Solution):"
n=1
while IFS=$'\t' read -r domain points path; do
  [[ "$domain" =~ ^# || -z "$path" ]] && continue
  printf '%2d. [%s, %s pts] %s\n' "$n" "$domain" "$points" "$path"
  n=$((n + 1))
done < "$TASKS"

start=$SECONDS
echo
echo "Clock started: $(date '+%H:%M'). Limit $((LIMIT_SECS / 60)) minutes. Press Enter when you are done."
read -r -t "$LIMIT_SECS" _ || echo "Time is up."
used=$(( (SECONDS - start) / 60 ))

: > "$RESULTS"
for p in "${paths[@]}"; do
  if VERIFY_TIMEOUT=15 "$p/verify.sh" >/dev/null 2>&1; then
    printf '%s\tPASS\n' "$p" >> "$RESULTS"
  else
    printf '%s\tFAIL\n' "$p" >> "$RESULTS"
  fi
done

echo "Time used: ${used} minutes"
python3 -m tools.python.mock score "$TASKS" "$RESULTS" "$@"
echo "Log the score in docs/tracker.md. Reset everything with: cka/mock/reset-all.sh $TASKS"
