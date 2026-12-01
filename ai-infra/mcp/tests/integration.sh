#!/usr/bin/env bash
# Integration for B54: run the HTTP server with the fake cluster on 127.0.0.1, drive it with curl,
# check the 401 path and the audit log, then run both unit suites. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
PORT="${PORT:-18765}"
fail() { echo "FAIL: $*" >&2; exit 1; }
printf '{"t-sre": {"iss": "https://idp.example.test", "sub": "alice", "role": "sre"}}\n' > "$WORK/tokens.json"
(cd "$HERE" && MCP_TOKENS_FILE="$WORK/tokens.json" exec python3 http_server.py --fake --port "$PORT" 2>"$WORK/audit.log") &
PID=$!
trap 'kill $PID 2>/dev/null || true; wait $PID 2>/dev/null || true; rm -rf "$WORK"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
URL="http://127.0.0.1:$PORT/mcp"
for _ in $(seq 1 50); do curl -s -o /dev/null "$URL" -X POST && break; sleep 0.1; done

rpc() { curl -s -X POST "$URL" -H 'Authorization: Bearer t-sre' -H 'Content-Type: application/json' -d "$1"; }
rpc '{"jsonrpc":"2.0","id":1,"method":"initialize"}' | grep -q '"tools"' || fail "initialize"
rpc '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | grep -q '"list_pods"' || fail "tools/list"
rpc '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_pods","arguments":{"namespace":"demo"}}}' \
  | grep -q 'web-1' || fail "tools/call"
rpc '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"list_pods","arguments":{"namespace":"demo; id"}}}' \
  | grep -q '"-32602"\|-32602' || fail "bad namespace was not rejected"
code="$(curl -s -o /dev/null -w '%{http_code}' -X POST "$URL" -d '{"jsonrpc":"2.0","id":5,"method":"tools/list"}')"
[[ "$code" == 401 ]] || fail "no token gave $code, want 401"
grep -q '"outcome": "ok"' "$WORK/audit.log" || fail "no ok audit record"
grep -q '"outcome": "bad_args"' "$WORK/audit.log" || fail "no bad_args audit record"
grep -q 't-sre' "$WORK/audit.log" && fail "bearer token leaked into the audit log"
python3 "$HERE/tests/test_server.py" >/dev/null 2>&1 || fail "core unit tests"
timeout 60 python3 -W ignore "$HERE/tests/test_transports.py" >/dev/null 2>&1 || fail "transport unit tests"
echo "PASS: MCP over HTTP works, rejects bad input and missing tokens, audits without secrets"
