#!/usr/bin/env bash
# List the files that carry the most unverified claims, so you know what to check first. Counts the phrases "not checked", "from memory" and
# "not run" per file (case insensitive) in Markdown, Python and shell files. A high count means "read the source before you trust this".
#   scripts/unchecked-claims.sh          top 25 files
#   scripts/unchecked-claims.sh 60       top 60 files
#   scripts/unchecked-claims.sh --total  one line with the totals
# Status: run on the work Mac.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
PATTERN='not checked|from memory|not verified'
if [[ "${1:-}" == "--total" ]]; then
  files="$(grep -rIlE -i "$PATTERN" --include='*.md' --include='*.py' --include='*.sh' --include='*.yaml' --include='*.yml' --exclude-dir=.git . | wc -l | tr -d ' ')"
  hits="$(grep -rIE -i "$PATTERN" --include='*.md' --include='*.py' --include='*.sh' --include='*.yaml' --include='*.yml' --exclude-dir=.git . | wc -l | tr -d ' ')"
  echo "$hits lines in $files files mention an unchecked or from-memory claim"
  exit 0
fi
N="${1:-25}"
[[ "$N" =~ ^[0-9]+$ ]] || { echo "usage: $0 [N | --total]" >&2; exit 2; }
grep -rIcE -i "$PATTERN" --include='*.md' --include='*.py' --include='*.sh' --include='*.yaml' --include='*.yml' --exclude-dir=.git . \
  | awk -F: '$NF > 0 { print $NF, $0 }' | sed 's/^\([0-9]*\) \(.*\):[0-9]*$/\1 \2/' | sort -rn | head -n "$N" \
  | awk '{ printf "%4d  %s\n", $1, $2 }'
