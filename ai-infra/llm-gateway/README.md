# LLM gateway: budgets, rate limits, routing, streaming (backlog B44)

Lab: kind-cka on the M1 with `ai-infra/llamacpp` as the backend. Free. Namespace `ai-gw-01`.
Status: unit, integration and performance tests pass on the build laptop; the kind deployment, functional and end-to-end tests are not run.

## Scenario

An AI platform ad asks for "LLM serving and routing (rate limiting, token streaming, load balancing, budgets)" (Scale, snippet in `docs/sweep-log.md`). `design/16-llm-gateway.md` describes one; this builds it: one OpenAI-compatible endpoint for every team, with per-team token budgets and rate limits, least-busy routing with fallback, streaming, metrics, and cost per token.

## Solution

```bash
python3 ai-infra/llm-gateway/tests/test_gateway.py     # 14 unit tests
python3 ai-infra/llm-gateway/tests/test_server.py      # 5 HTTP tests against a fake backend
python3 ai-infra/llm-gateway/tests/test_perf.py        # p95 overhead
ai-infra/llm-gateway/tests/e2e.sh                      # on kind: llama.cpp, gateway, functional test, cost rules
curl -s -H 'X-Team: team-a' -H 'Content-Type: application/json' \
  -d '{"model":"local","messages":[{"role":"user","content":"hi"}]}' localhost:18080/v1/chat/completions
```

## Explanation

| Part | Job | Code |
| --- | --- | --- |
| Precheck | Known team, valid body, budget left, rate allowed, all before any backend call | `Gateway.precheck` |
| Token bucket per team | Bursts allowed, steady rate enforced; 429 when empty | `Limiter` |
| Budget per team | Tokens from each response's `usage` charged; 402 when used up | `Budgets` |
| Least-in-flight routing | Send to the backend with fewest open requests | `Router.order` |
| Fallback and cooldown | A 5xx or unreachable backend is skipped for a cooldown; if all are down, still try | `Router.mark_failed` |
| Streaming | Server-sent events copied chunk by chunk; usage read from the final chunk | `server._stream` |
| Metrics and cost | Requests by team and code, tokens by team; recording rules turn tokens into cost per million tokens | `metrics`, `cost-rules.yaml` |

What the tests found: the stdlib HTTP server queues only 5 connections by default, so 8 concurrent clients got broken pipes; `request_queue_size = 128` fixed it.

Limits (honest): the team comes from a header, so put the gateway behind authentication that sets it; budgets live in memory per replica, so with 2 replicas each enforces its own copy (use Redis for a shared budget, design 07).

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_gateway.py` (14) | Build laptop | Pass |
| Integration | `tests/test_server.py` (5, real HTTP on localhost) | Build laptop | Pass |
| Functional | `tests/functional.sh` | M1 (kind) | Not run |
| End to end | `tests/e2e.sh` | M1 (kind) | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `tests/test_perf.py` (p95 overhead under 50 ms) | Build laptop | Pass, 4.3 ms |

## Break it and redo

1. Kill the llama.cpp pod during a stream and decide what the client should see.
2. Move budgets to Redis and run 2 replicas against one team.
3. Add a model alias map (`small` to one backend, `large` to another) and route by the request's `model`.

## Cloud Foundation tie-back

The same pattern as an egress or API gateway with per-account quotas: one controlled door, identity on every call, spend limits, and metrics that tell finance who used what.

## Sources

- `design/16-llm-gateway.md`; OpenAI chat completions API shape and server-sent events (MDN); Python `http.server` docs; FinOps cost-per-token formula (snippet, sweep cycle 6): not opened this cycle, not checked.
