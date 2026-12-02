# Acceptance and test map: B57 KServe

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Replica and scale-to-zero maths (7), manifests (5) | `python3 -m unittest tools.python.tests.test_replicas`, `ai-infra/kserve/tests/test_manifests.py` | Build laptop | Pass |
| Integration | CLI, YAML parse of all manifests, install refuses unpinned versions | `ai-infra/kserve/tests/integration.sh` | Build laptop | Pass |
| Functional | iris-raw Ready and returns two predictions | `ai-infra/kserve/verify.sh` | M1 (kind) | Not run |
| End to end | Install, raw answers, serverless scales to zero and wakes, canary at 10% | `ai-infra/kserve/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 replica calculations under 1 s | `test_replicas.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | 20 requests/s, 1.5 s each, 8 per replica | you size it | 30 in flight, 6 replicas at 70% target | `python3 -m tools.python.replicas` |
| 2 | a model idle 80% of the day with a 120 s cold start and a 5 s budget | you decide | keep one replica warm; say why | `test_not_when_cold_start_breaks_slo` |
| 3 | the serverless service | it idles, then gets a request | pods go to zero, the request still succeeds, you note the cold start time | `tests/e2e.sh` |
| 4 | an interviewer asks "KServe, llm-d or your own gateway?" | you answer in 3 minutes | KServe for a standard serving API and scale to zero, llm-d for cache-aware LLM routing at scale, a gateway for budgets, auth and fallback in front of either | README, spoken |
