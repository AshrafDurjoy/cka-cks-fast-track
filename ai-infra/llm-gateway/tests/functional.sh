#!/usr/bin/env bash
# Functional test against the deployed gateway on kind: a team gets answers, an unknown team is refused,
# metrics count both. Needs deploy.yaml applied and llama.cpp up. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=ai-gw-01
PORT="${PORT:-18080}"

kc -n "$NS" rollout status deploy/llm-gateway --timeout=120s >/dev/null || fail "gateway not Ready"
kc -n "$NS" port-forward svc/llm-gateway "$PORT:8080" >/dev/null 2>&1 &
pf=$!
trap 'kill $pf 2>/dev/null || true' EXIT
sleep 2
body='{"model":"local","messages":[{"role":"user","content":"Say OK"}]}'
code() { curl -s -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' -H "X-Team: $1" -d "$body" "http://127.0.0.1:$PORT/v1/chat/completions"; }
[[ "$(code team-a)" == "200" ]] || fail "team-a should get 200"
[[ "$(code nobody)" == "403" ]] || fail "unknown team should get 403"
curl -s "http://127.0.0.1:$PORT/metrics" | grep -q 'gateway_tokens_total{team="team-a"}' || fail "no token metric for team-a"
pass "gateway answers team-a, refuses unknown teams, and counts tokens"
