# System design practice

Status: not run. Plan day 27 (3 designs, 40 minutes each, spoken and recorded). Roadmap M17 (designs 01-03) in the holiday month, M27 (all 20) in Phase 2: one new design a week, then each one again cold. System design appears in 6 of the 20 counted ads and in every lab and trading-firm onsite described in `docs/research/hiring-bar.md`.

| Design | Topic |
| --- | --- |
| `01-model-serving-platform.md` | Internal LLM serving for 50 teams |
| `02-multi-tenant-cluster.md` | Shared Kubernetes for 20 teams |
| `03-observability-pipeline.md` | Metrics, logs and traces at fleet scale |
| `04-gpu-training-scheduler.md` | 2,000 GPUs shared by 6 teams, gang scheduling |
| `05-checkpoint-storage.md` | 1 TB checkpoints every 30 minutes |
| `06-model-distribution.md` | 300 GB of weights to 1,000 workers in 15 minutes |
| `07-rate-limiter.md` | Per-key limits across 50 gateways |
| `08-cicd-500-services.md` | CI/CD and GitOps for 500 services |
| `09-secrets-management.md` | Secrets for 500 services, rotation, audit |
| `10-multi-region-api.md` | Active-active API in two regions |
| `11-audit-log-pipeline.md` | Tamper-evident audit logs for 7 years |
| `12-cluster-fleet-upgrades.md` | Upgrading 50 clusters three times a year |
| `13-training-failure-detection.md` | Hangs and bad GPUs in 1,024-GPU runs |
| `14-market-data-distribution.md` | Microsecond market data in a rack (Track T) |
| `15-batch-job-queue.md` | 1 million jobs a day on Kubernetes |
| `16-llm-gateway.md` | Routing, budgets and guardrails for model calls |
| `17-rag-retrieval.md` | Permission-aware search over 10 million documents |
| `18-service-discovery-dns.md` | DNS for 20 clusters and on-premises |
| `19-cost-chargeback.md` | Spend per team across accounts, clusters and GPUs |
| `20-paging-incidents.md` | Alert routing, escalation, incident records |
| `21-serving-sizing.md` | 70B model at 150 ms TTFT and 40 tokens/s (with `tools/python/sizing.py`) |
| `22-gpu-buying.md` | Buying GPUs for training plus inference: commitments, blocks, spot, regret (with `gpu/cost/commit.py`) |
| `23-serving-stacks.md` | vLLM or SGLang, and Deployment, KServe, llm-d, Dynamo or LWS (with `tools/python/stack_choice.py`) |
| `24-gpu-schedulers.md` | Kueue, Volcano, KAI, YuniKorn or Slurm: admission vs placement (with `gpu/scheduler-bakeoff`) |

The 40-minute shape, every time:
1. Requirements and what is out of scope (5 minutes).
2. Numbers, said out loud with assumptions (7 minutes).
3. Diagram and components, each with a reason (13 minutes).
4. Failure modes (8 minutes).
5. Trade-offs (5 minutes).
6. What you would build first (2 minutes).

Practice method: read the worked design, then close it and give it out loud against a timer, recording yourself. Score the recording on whether you stated assumptions, did the maths, named failure modes and made a choice. A week later, do a new variant cold (for example: the serving platform for 500 teams, or with a hard 300 ms latency target).
