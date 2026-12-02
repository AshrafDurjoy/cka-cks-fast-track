#!/usr/bin/env bash
# End to end plus performance: build the cluster from nothing (timed against a threshold), run the
# integration and functional tests, do the maintenance runbook on bm-w1, then tear down. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
MAX_UP_SECONDS="${MAX_UP_SECONDS:-900}"   # performance threshold: a full rebuild in 15 minutes (not measured)

python3 "$HERE/tests/test_config.py"
t0=$(date +%s)
"$HERE/up.sh"
took=$(( $(date +%s) - t0 ))
echo "rebuild took ${took}s (threshold ${MAX_UP_SECONDS}s)"
[[ "$took" -le "$MAX_UP_SECONDS" ]] || { echo "FAIL: rebuild slower than threshold"; exit 1; }
"$HERE/tests/integration.sh"
"$HERE/verify.sh"
kubectl --context bm cordon bm-w1
kubectl --context bm drain bm-w1 --ignore-daemonsets --delete-emptydir-data --timeout=5m
kubectl --context bm uncordon bm-w1
"$HERE/verify.sh"   # still serving after maintenance
[[ "${KEEP:-0}" == "1" ]] || "$HERE/down.sh"
echo "e2e: PASS"
