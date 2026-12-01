# Roadmap and materials: until a £500k offer

Every module has a GPU angle. Status: `todo`, `written` (files exist, not run) or `run` (you ran it on your Mac or in a sandbox and it worked).

## Is £500k realistic?

Evidence from the 20-ad count and searches (snippets marked):
- The highest stated pay in a read ad: Anthropic Staff Cluster Infrastructure, £325-485k **base**. Total pay with equity is higher (not stated in the ad).
- Levels.fyi snippets: OpenAI London median total about $518k, Meta Staff London median about $507k, Citadel London software engineer median about £320k (snippet only).
- So £500k total pay exists in London, at **Staff level** in frontier labs, top trading firms and big tech. It does not exist at enterprise Senior level (ads seen: £93-182k).

What it takes (inference from the ads, not a guarantee):
1. Staff-level scope: you led infrastructure that many teams depend on, with numbers.
2. Coding and system design that pass a top-tier onsite.
3. Deep, current AI infrastructure: GPU clusters, scheduling, distributed training and inference at scale.

Honest timeline: 2-4 years for most people from a Senior cloud role. The plan below aims for the fast end and has gates, so you know early if it is slipping.

## Phases

| Phase | When | Target | Pay seen | Gate |
| --- | --- | --- | --- | --- |
| 0 | Holiday month | Market ready for Senior AI infra | | CKA, 4 projects, 10 applications |
| 1 | Months 2-6 | Senior AI / ML platform or GPU infra role | £120-180k (Wise, Microsoft AI bands) | Offer accepted |
| 2 | Months 6-18 | Senior or Staff at an AI company, GPU cloud or trading-firm platform team | £180-300k total (Google Staff SRE base £180-198k, hedge fund platform £180k base) | Offer at band A |
| 3 | Months 18-36 | Staff infrastructure at a frontier lab or top trading firm | £325-485k base, £500k+ total | **£500k offer** |

Phase 1 is a stepping stone. The real goal of phase 1 is a job where you run GPU or AI infrastructure every day, because phase 3 hires on that experience.

## GPU in every module

GPU cannot run on the laptop (kind has no GPU). Local work uses CPU and simulates GPU scheduling. Real GPU work runs in short, time-boxed cloud sessions. **Every GPU session is your spending decision.** Budget alarm first, destroy after, cost written in `docs/gpu-spend.md`.

## Modules

### Phase 0: holiday month (`docs/30-day-plan.md`)

| # | Module | GPU angle | Materials | Status |
| --- | --- | --- | --- | --- |
| M01 | Lab setup | Note what kind cannot do (no GPU) and why | `scripts/`, `Makefile`, `docs/START-HERE.md` | written |
| M02 | Kubernetes core and troubleshooting 01-15 | Scenario 15: pin a model to the GPU node with labels and taints | `cka/troubleshooting/01-15` | written |
| M03 | Cluster admin and scenarios 16-20 | Scenario: GPU node drained for upgrade, model pod rescheduled | `cka/troubleshooting/16-20`, kubeadm lab | todo |
| M04 | Observability | GPU metrics: DCGM exporter metric names, GPU utilisation and memory alerts (simulated locally with a fake exporter) | `observability/` | todo |
| M05 | Python tools with tests | Tool: report GPU requests vs capacity per node from the Kubernetes API | `tools/python/` | todo |
| M06 | Terraform EKS, GitOps, CI/CD | GPU node group with taints, NVIDIA device plugin via ArgoCD | `terraform/eks-lab`, `gitops/` | written (EKS), todo (GitOps) |
| M07 | Model serving on CPU (llama.cpp) | Same manifests made GPU-ready: `nvidia.com/gpu` limits, tolerations, node selector | `ai-infra/stage1-*` | written (Ollama), todo (llama.cpp) |
| M08 | Benchmark tool | TTFT, p50, p95, tokens per second, memory; GPU fields for later runs | `tools/python/bench/` | todo |
| M09 | **GPU session 1** (2-4 hours) | One GPU node on EKS, NVIDIA GPU Operator, vLLM, same benchmark, cost per million tokens | `ai-infra/gpu-session-1/` | todo |
| M10 | AI guardrails | GPU instance cost-tag guardrail proven | `terraform/modules/ai-guardrails` | written |
| M11 | Go basics and a Kubernetes CLI | CLI lists GPU allocation per node and pod | `tools/go/` | todo |
| M12 | Interview pack | 30 questions, at least 8 on GPU and serving | `docs/interview-questions.md` | todo |
| M13 | CV and stories | Stories framed with GPU and AI infra words from the ads | `docs/cv-notes.md` | todo |

### Phase 1: months 2-6 (about 10 hours a week, plus the day job)

| # | Module | GPU angle | Materials | Status |
| --- | --- | --- | --- | --- |
| M14 | GPU scheduling on Kubernetes | Device plugin, GPU Operator, time-slicing, MIG, node feature discovery | `gpu/scheduling/` | todo |
| M15 | Batch and queueing | Kueue quotas per team, fair share, preemption of GPU jobs | `gpu/kueue/` | todo |
| M16 | Inference at scale | vLLM: KV cache, continuous batching, tensor parallel, autoscaling on queue depth (KEDA), prefix caching | `ai-infra/vllm/` | todo |
| M17 | GPU observability and cost | DCGM dashboards, idle-GPU alert, cost per team, chargeback report | `gpu/cost/` | todo |
| M18 | Coding to interview level | Problems in Python, then Go, timed | `coding/` | todo |
| M19 | **GPU session 2** | Autoscaling vLLM on 2 GPUs, measured | `ai-infra/gpu-session-2/` | todo |

### Phase 2: months 6-18

| # | Module | GPU angle | Materials | Status |
| --- | --- | --- | --- | --- |
| M20 | Distributed training infra | PyTorch DDP basics, NCCL, what all-reduce needs from the network, checkpointing to storage | `gpu/training/` | todo |
| M21 | Ray and Slurm | KubeRay cluster, Slurm basics, when labs use which | `gpu/ray-slurm/` | todo |
| M22 | GPU networking and storage | InfiniBand and RoCE basics, topology-aware scheduling, fast storage for checkpoints | `gpu/fabric/` | todo |
| M23 | Distributed systems | Raft, replication, failure modes, etcd internals | `distsys/` | todo |
| M24 | System design | 20 designs, at least 10 GPU-heavy (training cluster, inference platform, GPU scheduler, multi-region serving) | `design/` | todo |
| M25 | Go Kubernetes controller | Controller that reclaims idle GPU pods | `tools/go/gpu-reclaimer/` | todo |
| M26 | **GPU session 3** | Multi-node training run (2 nodes), NCCL test, measured | `gpu/training/session-3/` | todo |

### Phase 3: months 18-36

| # | Module | GPU angle | Materials | Status |
| --- | --- | --- | --- | --- |
| M27 | Staff-level stories | Each story: scope, teams affected, GPU hours or money saved, incidents prevented | `docs/staff-stories.md` | todo |
| M28 | Fleet-scale thinking | Thousands of GPUs: failure rates, node health checks, automatic drain and replace | `design/fleet/` | todo |
| M29 | Open-source contribution | One merged PR to a GPU or Kubernetes project (Kueue, KubeRay, vLLM, GPU Operator) | links | todo |
| M30 | Top-tier interview loop | Mock onsites, referrals, 15 applications to band S | `docs/applications.md` | todo |

## Gates (check each quarter)

| By | Must be true | If not |
| --- | --- | --- |
| Month 1 | CKA passed, 10 applications sent | Spend 2 more weeks on gaps, keep applying |
| Month 6 | In a role that runs GPU or AI infra | Apply wider: GPU clouds, AI start-ups, consultancies with AI practices |
| Month 12 | Coding target met 4 times in a row | Move hours from new topics to coding |
| Month 18 | Band A offer, or Staff-level scope in current role | Stay one more year, lead a GPU platform project |
| Month 24-36 | Band S onsites passed | Recount ads and re-plan |

## Spend (all your decision)

| Item | When |
| --- | --- |
| CKA exam | Holiday week 2 |
| EKS sandbox (no GPU) | Holiday week 3, destroyed nightly |
| GPU sessions 1-3 | Time-boxed, 2-8 hours each |
| CKS exam | Phase 1 or 2, if the recount supports it |

Check current prices before each item. I have not checked them.
