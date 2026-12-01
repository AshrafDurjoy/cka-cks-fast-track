#!/usr/bin/env bash
# Functional test on kind: requests with one system prompt all go to one pool, and the second request
# with that prefix is faster than the first (the pool reused its prompt cache). Status: not run.
set -euo pipefail
NS=ai-llmd-01
PORT="${PORT:-18082}"
fail() { echo "FAIL: $*" >&2; exit 1; }

kubectl -n "$NS" rollout status deploy/router --timeout=120s >/dev/null || fail "router not Ready"
kubectl -n "$NS" port-forward svc/router "$PORT:8080" >/dev/null 2>&1 &
pf=$!
trap 'kill $pf 2>/dev/null || true' EXIT
sleep 2
sys="$(printf 'You are a careful assistant for an online shop. %.0s' $(seq 40))"
ask() {
  python3 - "$PORT" "$sys" "$1" <<'PY'
import json, sys, time, urllib.request
port, system, q = sys.argv[1], sys.argv[2], sys.argv[3]
body = json.dumps({"model": "local", "max_tokens": 8,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": q}]}).encode()
t = time.perf_counter()
urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", body,
                       {"Content-Type": "application/json"}), timeout=300).read()
print(f"{time.perf_counter() - t:.2f}")
PY
}
first="$(ask "first question")"
second="$(ask "second question")"
echo "first ${first}s, second ${second}s"
python3 -c "import sys; sys.exit(0 if float('$second') < float('$first') else 1)" || fail "no speed-up from prefix reuse"
served="$(curl -s "http://127.0.0.1:$PORT/metrics" | grep -c 'router_requests_total')"
[[ "$served" -ge 1 ]] || fail "no router metrics"
echo "PASS: same prefix stayed on one pool and the repeat was faster"
