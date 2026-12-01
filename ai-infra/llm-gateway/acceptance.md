# Acceptance: B44 LLM gateway

Status: not run. Ashraf ticks each line on the M1.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | the gateway in front of two backends, one dead | a team sends a chat request | it gets an answer from the live backend | `python3 ai-infra/llm-gateway/tests/test_server.py` | |
| 2 | team-b has a 4-token budget | it sends two requests | the second gets 402 and no backend is called | `test_server.py` (budget test) | |
| 3 | a streaming request | the backend streams | chunks reach the client unchanged and usage from the last chunk is charged | `test_server.py` (stream test) | |
| 4 | 200 requests from 8 clients | they go through the gateway | p95 added latency is under 50 ms | `python3 ai-infra/llm-gateway/tests/test_perf.py` (4.3 ms on the build laptop) | |
| 5 | the gateway on kind in front of llama.cpp | team-a and an unknown team call it | 200 and 403, and token metrics per team | `ai-infra/llm-gateway/tests/functional.sh` | |
| 6 | Prometheus scraping the gateway | an hour of traffic | cost per million tokens and cost per team appear | `ai-infra/llm-gateway/tests/e2e.sh`, then query `team:gateway_cost_gbp:1h` | |
