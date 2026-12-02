# Distributed inference: cache-aware routing, llm-d, Dynamo (backlog B48)

Lab: kind-cka on the M1 with two CPU llama.cpp pools. Free. Real llm-d and Dynamo need GPUs (paid, `docs/m1-free-path.md`). Namespace `ai-llmd-01`.
Status: unit, simulation and HTTP integration tests pass on the build laptop; the kind deployment, functional and end-to-end tests are not run.

## Scenario

KubeCon 2026 put inference at the centre: llm-d joined the CNCF Sandbox, NVIDIA Dynamo 1.0 shipped, and the Gateway API Inference Extension is supported by Envoy Gateway, kgateway, GKE and Azure (snippets in `docs/sweep-log.md`, cycles 2, 9 and 15). The common idea: route each request to the replica that already holds its prompt in cache. Build a small version and measure why it matters.

## Solution

```bash
python3 ai-infra/llm-d/tests/test_router.py        # affinity, spread, failover, spill
python3 ai-infra/llm-d/tests/test_hitrate.py       # prefix cache hit rate: affinity vs round robin
python3 ai-infra/llm-d/tests/test_server.py        # HTTP front with three fake backends
ai-infra/llm-d/tests/e2e.sh                        # two llama.cpp pools on kind, functional test
```

## Explanation

| Idea | Here | In the real systems |
| --- | --- | --- |
| Prefix (KV) cache | `--cache-reuse` in llama.cpp, simulated LRU in `test_hitrate.py` | vLLM automatic prefix caching, SGLang RadixAttention, LMCache offload |
| Affinity routing | Rendezvous hash of the system prompt | llm-d Endpoint Picker scores replicas by real KV-cache contents, queue depth and load |
| Failover | A failed backend is marked down; only its tenants move | Health and readiness from the gateway |
| Spill on load | `max_in_flight` sends hot tenants to the second choice | Queue-depth scoring in the picker |
| Prefill and decode split | Not modelled (CPU) | llm-d and Dynamo run prefill and decode on separate GPU pools and move KV cache between them |
| Gateway integration | Our own HTTP front | Gateway API `InferencePool` backend plus an Endpoint Picker via Envoy ext-proc |

Simulation result: 98% prefix cache hits with affinity, 67% with round robin (200 tenants, skewed traffic, 4 backends, 50 cache slots each). A miss means recomputing the whole prompt, so for long system prompts this is the difference in time to first token and in GPUs needed.

When round robin is fine: short prompts with no shared prefix, or one replica.

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_router.py` (7) | Build laptop | Pass |
| Integration | `tests/test_server.py` (4, real HTTP on localhost) | Build laptop | Pass |
| Functional | `tests/functional.sh` | M1 (kind) | Not run |
| End to end | `tests/e2e.sh` | M1 (kind) | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `tests/test_hitrate.py` (gain at least 20 points) | Build laptop | Pass (98% vs 67%) |

## Break it and redo

1. Set `PREFIX_CHARS = 10` so many tenants share a key, and watch one backend get hot.
2. Make the router read each backend's `/metrics` and prefer the least loaded among the top two choices.
3. Replace the front with Envoy Gateway plus an InferencePool and write down what changed.

## Cloud Foundation tie-back

Session affinity at a load balancer is the old version of this: keep a user on the server that has their state. The new state is the model's cache, and it is worth more than a session.

## Sources

- llm-d docs and llm-d-router README (Endpoint Picker), Gateway API Inference Extension docs (InferencePool), NVIDIA Dynamo docs, vLLM production stack docs, llama.cpp server README (`--cache-reuse`): seen as snippets in sweep cycles 2, 9 and 15, not opened, not checked.
