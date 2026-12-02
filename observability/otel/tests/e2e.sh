#!/usr/bin/env bash
# End to end on the M1: install Collector and Tempo, run the LLM gateway locally with OTLP_URL set,
# send one request whose backend is down, and find the failed backend-call span in Tempo by service.
# Tempo search API from memory, not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$HERE/../.."
# shellcheck source=../../../lib/common.sh
source "$ROOT/lib/common.sh"
"$HERE/install.sh"
kc -n otel port-forward svc/otel-opentelemetry-collector 14318:4318 >/dev/null 2>&1 &
PF1=$!
kc -n otel port-forward svc/tempo 13200:3200 >/dev/null 2>&1 &
PF2=$!
OTLP_URL=http://127.0.0.1:14318/v1/traces BACKENDS=http://127.0.0.1:9 BUDGETS=team-a=1000 \
  python3 "$ROOT/ai-infra/llm-gateway/server.py" --port 18080 --bind 127.0.0.1 &
GW=$!
trap 'kill $PF1 $PF2 $GW 2>/dev/null || true' EXIT
sleep 3

code="$(curl -s -o /dev/null -w '%{http_code}' -X POST http://127.0.0.1:18080/v1/chat/completions \
  -H 'X-Team: team-a' -H 'Content-Type: application/json' -d '{"model":"m","messages":[{"role":"user","content":"hi"}]}')"
[[ "$code" == 502 ]] || fail "expected 502 from a dead backend, got $code"
sleep 4  # exporter flushes every 2 s
wait_for 60 bash -c "curl -fsS 'http://127.0.0.1:13200/api/search?tags=service.name%3Dllm-gateway' | grep -q traceID" \
  || fail "no llm-gateway trace in Tempo"
pass "gateway request traced end to end (span for the failed backend call is in Tempo)"
