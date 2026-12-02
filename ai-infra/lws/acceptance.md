# Acceptance and test map: B65 multi-node serving with LWS

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Group availability, binomial capacity, replicas needed, Monte Carlo check (5); manifests (2) | `python3 ai-infra/lws/tests/test_group_sim.py`, `test_manifests.py` | Build laptop | Pass |
| Integration | CLI cases, suites, install guard | `ai-infra/lws/tests/integration.sh` | Build laptop | Pass |
| Functional | Killing one worker recreates its whole group; the other group is untouched | `ai-infra/lws/verify.sh` | M1 (kind) | Not run |
| End to end | Install, apply, verify; DS=1 scales decode without touching prefill | `LWS_VERSION=v1.0.0 ai-infra/lws/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 sizing questions under 1 s | `test_group_sim.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | 8-pod groups, pod MTBF 30 days, 10 minute restart | you size for 4 serving groups at 99.9% | 5 groups, 40 pods, and why spare groups beat bigger groups | `python3 ai-infra/lws/group_sim.py` |
| 2 | a running LWS | one worker dies | its leader restarts too and the other group keeps serving | `verify.sh` |
| 3 | a DisaggregatedSet | decode traffic grows | decode scales on its own, prefill is untouched | `DS=1 tests/e2e.sh` |
| 4 | an interviewer asks "how do you serve a 405B model that needs 16 GPUs across 2 nodes?" | you answer in 4 minutes | LWS groups, group restart, spare groups from the availability maths, topology placement (B62), prefill and decode split (DisaggregatedSet, llm-d) | spoken |
