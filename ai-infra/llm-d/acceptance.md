# Acceptance: B48 distributed inference routing

Status: not run. Ashraf ticks each line on the M1.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | the router | requests share a system prompt | they all go to one backend, and different tenants spread across backends | `python3 ai-infra/llm-d/tests/test_router.py` | |
| 2 | a backend fails | requests continue | only that backend's tenants move | `test_router.py`, `test_server.py` | |
| 3 | 20,000 skewed requests in simulation | routed by affinity and by round robin | affinity's prefix cache hit rate is at least 20 points higher (98% vs 67% here) | `python3 ai-infra/llm-d/tests/test_hitrate.py` | |
| 4 | two llama.cpp pools on kind | the same long prompt is sent twice | the second answer is faster | `ai-infra/llm-d/tests/functional.sh` | |
| 5 | an interviewer asks how llm-d, Dynamo and a Gateway API inference gateway route | you answer | you cover prefill and decode split, KV-cache-aware routing, the InferencePool and Endpoint Picker, and when plain round robin is fine | Record yourself | |
