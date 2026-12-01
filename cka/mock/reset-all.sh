#!/usr/bin/env bash
# Runs reset.sh for every task in a mock file and removes the logs. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
TASKS="${1:-$HERE/mock-a.tsv}"
cd "$ROOT"
grep -v '^#' "$TASKS" | awk -F'\t' 'NF==3 {print $3}' | while read -r p; do
  echo "reset $p"
  "$p/reset.sh" >/dev/null 2>&1 || echo "  reset failed for $p" >&2
done
rm -f "$HERE"/.setup-*.log "$HERE/results.tsv"
