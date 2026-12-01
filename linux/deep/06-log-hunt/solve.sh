#!/usr/bin/env bash
# Scripted solution: count each known fault signature, take the one that repeats (the decoy appears
# once), report its earliest timestamp, and show 5xx per minute around it. This is the shortest command
# path from answers.md. Status: run on the build laptop.
#   ./solve.sh <scenario-dir>       -> prints "<cause> <first_seen>"
set -euo pipefail
D="${1:?scenario dir}"
# cause|signature pairs (plain list: macOS ships bash 3.2, which has no associative arrays)
SIGS="disk_full|No space left on device
oom_kill|Out of memory: Killed process
clock_skew|System clock wrong by
dns_timeout|lookup db.internal: i/o timeout
cert_expired|x509: certificate has expired
pool_exhausted|timeout acquiring connection from pool"
best="" best_sig="" best_n=0
while IFS='|' read -r cause sig; do
  n="$(cat "$D"/app.log "$D"/kern.log "$D"/journal.txt | grep -c -F "$sig" || true)"
  if (( n > best_n )); then best="$cause" best_sig="$sig" best_n="$n"; fi
done <<<"$SIGS"
[[ -n "$best" && "$best_n" -ge 2 ]] || { echo "no repeating fault signature found" >&2; exit 1; }
first="$(grep -h -F "$best_sig" "$D"/app.log "$D"/kern.log "$D"/journal.txt | sort | head -1 | cut -d' ' -f1)"
if [[ "${VERBOSE:-0}" == 1 ]]; then
  echo "signature counts: $best=$best_n (anything with 1 is a decoy)" >&2
  echo "5xx per minute (minute count):" >&2
  awk '$9 ~ /^5/ {split($4, t, "T"); print substr(t[2], 1, 5)}' "$D/access.log" | sort | uniq -c | sort -k2 | tail -40 >&2
fi
echo "$best $first"
