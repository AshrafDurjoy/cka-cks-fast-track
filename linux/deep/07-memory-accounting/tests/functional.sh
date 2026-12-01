#!/usr/bin/env bash
# Functional for B78 on the M1: start the two pods, wait for grower to be OOM killed, read filler's real cgroup files through
# snapshot.sh and memstat.py, check verify fails, fix grower, check verify passes. Needs kind cluster cka. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cka}"
NS=lnx-deep-07
fail() { echo "FAIL: $1" >&2; exit 1; }
k() { kubectl --context "$KUBE_CONTEXT" -n "$NS" "$@"; }
TMP="$(mktemp -d "${TMPDIR:-/tmp}/memlab.XXXXXX")"
trap '"$HERE/reset.sh" >/dev/null 2>&1 || true; rm -rf "$TMP"' EXIT
"$HERE/setup.sh"
oom=""
for _ in $(seq 1 40); do
  r="$(k get pod grower -o jsonpath='{.status.containerStatuses[0].state.terminated.reason}{.status.containerStatuses[0].lastState.terminated.reason}' 2>/dev/null || true)"
  if [[ "$r" == *OOMKilled* ]]; then oom=yes; break; fi
  sleep 3
done
[[ "$oom" == yes ]] || fail "grower was never OOMKilled (the 64Mi limit may be too generous for this shell; see the README)"
"$HERE/snapshot.sh" filler "$TMP" >/dev/null
python3 "$HERE/memstat.py" "$TMP" | grep -q 'page cache' || fail "filler not read as page cache heavy"
if "$HERE/verify.sh" >/dev/null 2>&1; then fail "verify passed before the fix"; fi
"$HERE/solution.sh"
"$HERE/verify.sh" || fail "verify failed after the fix"
echo "PASS: OOM kill seen, cache heavy pod read correctly, fix verified"
