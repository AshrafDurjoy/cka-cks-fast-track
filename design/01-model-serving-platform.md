# Design 01: an internal model serving platform

Status: not run. 40-minute spoken design (plan day 27). All numbers are invented assumptions for practice, not measurements.

## 0-5 min: requirements (ask, then state)

- Users: 50 product teams, each wants to serve one or more open-weights models behind an API.
- Traffic (assumed): 200 requests per second at peak across all models, 80% chat, prompts about 1,000 tokens, outputs about 200 tokens.
- Latency SLO (assumed): time to first token p95 under 1.5 s, full response p95 under 8 s; availability 99.5%.
- Constraints: regulated firm, data must stay in two UK and EU regions, every call logged, cost per team visible.
- Out of scope: training and fine-tuning (say so).

## 5-12 min: numbers

| Item | Working |
| --- | --- |
| Output tokens per second at peak | 200 req/s x 200 tokens = 40,000 tokens/s |
| Per-GPU throughput (assumed, batched, mid-size model) | about 2,000 tokens/s |
| GPUs for peak | 40,000 / 2,000 = 20 GPUs, plus 30% headroom = 26 |
| Weights per replica (8B at FP16) | about 16 GB, fits one 24 to 80 GB GPU with KV cache room |
| KV cache budget | rest of GPU memory after weights, sets max concurrent requests per replica |

Say the assumptions out loud and how you would measure them (`tools/python/bench.py`, `gpu/session-1`).

## 12-25 min: design

```text
client -> API gateway (auth, quotas, logging) -> router (model name -> serving pool)
       -> serving pool per model (vLLM pods on GPU node pool, autoscaled on queue depth)
       -> weights from object storage, cached on node-local disk
side:  metrics (DCGM, server metrics) -> Prometheus -> SLO and cost dashboards
       logs (prompt metadata, not content, unless policy allows) -> central log account
       control plane: model registry + self-service CR ("ModelDeployment") -> operator renders pools
```

| Component | Choice | Why |
| --- | --- | --- |
| Gateway | Shared, with per-team keys and rate limits | One place for auth, quotas, audit logs |
| Serving runtime | vLLM (OpenAI-compatible) as the standard | Continuous batching, paged KV cache; one runtime to support |
| Scheduling | GPU node pools with taints, Kueue quotas per team | Fair share and no team starves the rest |
| Autoscaling | KEDA on queue depth or in-flight requests, min replicas above zero for latency-critical models | CPU is the wrong signal; model load takes minutes |
| Weights | Object storage with encryption, pulled once per node, read-only mounts | Fast restarts, no weights in images |
| Self-service | `ModelDeployment` custom resource plus operator, with guardrails baked in | Teams declare intent; the platform owns the how |
| Guardrails | Approved models and regions, logging on, cost tags required | `terraform/modules/ai-guardrails` |

## 25-33 min: failure modes

| Failure | Mitigation |
| --- | --- |
| GPU node or GPU fault (XID errors) | Health checks drain and replace the node; at least 2 replicas per production model across zones |
| Traffic spike | Queue with admission limits, shed low-priority traffic, warm spare capacity |
| Bad model version | Canary with SLO-based analysis, automatic rollback (`observability/rollouts`) |
| Out of GPU capacity in a zone | Multi-zone node pools, capacity reservations for critical models |
| Noisy neighbour | Quotas and per-team rate limits at the gateway |

## 33-38 min: trade-offs

- Dedicated pools per model (simple, wasteful) versus shared pools with multi-model serving (efficient, complex).
- Scale-to-zero (cheap) versus warm minimum (fast first token).
- Self-hosted open models versus a managed model API: control and data boundaries versus operations cost.

## 38-40 min: what I would build first

1. Gateway plus one standard vLLM pool with SLOs and cost per team.
2. Self-service CR once three teams are on it.
3. Shared pools and Kueue when utilisation data shows waste.

## Sources

- vLLM docs, KServe docs, Kueue docs, KEDA docs (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
