# GOAL: Top-tier UK AI infrastructure engineer

## One line

Land a £500k total-pay offer as a Staff AI infrastructure engineer in the UK. That is a lab or big-tech outcome 18 to 36 months out, via a Senior AI infra role first. The 12-month checkpoint is the first senior offer at a higher-paying employer type (AI company, GPU cloud, trading firm, big tech), not £500k. AI and GPU infrastructure is the target and the theme of every module. The skills come from what real UK ads ask for. I learn from working solutions, then prove it by rebuilding cold.

Full path, phases, gates and every module (each with a GPU angle): `docs/roadmap.md`.

## The evidence (20 live UK ads, read in full, 2026-12-01)

Full table, links and caveats: `docs/ad-count-2026-12.md`. Groups: frontier labs, GPU and AI companies, enterprise and fintech, trading firms (5 each).

| Skill | Ads (of 20) | Required |
| --- | --- | --- |
| Python | 14 | 10 |
| Kubernetes | 13 | 8 |
| Observability (Prometheus, Grafana) | 12 | 7 |
| Distributed systems | 11 | 7 |
| Networking | 10 | 5 |
| Terraform | 9 | 7 |
| CI/CD | 9 | 6 |
| Go | 8 | 6 |
| On-call / SRE | 7 | 6 |
| System design, security / IAM, Linux internals, model serving | 6 each | 3-4 each |
| GPU / CUDA, governance, storage | 5 each | 2-3 each |
| AWS | 3 | 1 |
| Landing zones | 0 | 0 |

What it means:
1. AI infrastructure jobs are mostly general infrastructure skills applied to AI workloads. Learning the top skills is learning AI infra.
2. Python is the biggest gap. It appears in more ads than Kubernetes.
3. Model serving is a plus (6 of 20), not the core.
4. My Cloud Foundation edge counts, but under the ads' words: Terraform, networking, security and IAM, governance, cost. No ad says "landing zone".
5. The cloud vendor matters little. AWS appears in 3 ads.

Pay stated in the ads: Anthropic Staff £325-485k; Wise Staff and Lead £135-182k plus stock; Microsoft AI Senior £93.5-161.8k base; Lloyds Lead £93-109k.

Limits: 20 ads is a small sample, several were weak fits, some were read through job-board copies, and many live ads had already been removed. Recount every quarter.

## What the deep research changed (`docs/research/synthesis.md`)

Sources opened, small samples, medium confidence unless stated.

- **My edge sells under other words.** "Landing zone plus AI" is asked for in 0 of 44 ads (two counts). Say "Terraform, networking, security and cost at enterprise scale, applied to AI and GPU platforms". The regulated-AI angle is real (BoE/FCA, SS1/23) but shows no pay premium, so it is a plus, not the headline.
- **Staying in enterprise caps pay.** London platform median about £87.5k, 90th percentile about £100-115k. Contract medians £540-575 a day, flat to down 10-20% since 2024, 90th percentile £779. Claims of £900-1,100 a day are not supported. Contracting is not clearly better after IR35 and gaps.
- **Pay rises 2 to 4 times by employer type, not by skill.** Lab ads: £194-485k base. Big tech and trading-firm totals are self-reported, tiny samples. Do not plan on equity-inflated levels.fyi totals as cash. Trading-firm infrastructure pay: not found.
- **Coding is tested almost everywhere.** Estimated prep (my judgement, not sourced): 120-200 hours for a practical SRE bar, 300-600 for Google SRE or Meta production engineer, 400-700 for lab-level coding.
- **Reachable in 12 months (judgement):** neoclouds yes; trading Linux and systems roles plausible but selective; Google SRE and Meta production engineer plausible with 300-600 hours; AI labs 18 to 36 months via an intermediate role.
- **AI platform skills are a plus** (model serving in 6 of 20 ads), not the core. The core is Python, Kubernetes depth, Linux and networking, observability.

Still to verify: ITJobsWatch medians for Kubernetes, Python, Go and GPU against Terraform; one recruiter conversation per target group; 20 more trading-firm ads.

## Learning goal

Learn, in this order, the skills the ads ask for most:

1. Kubernetes operations. The CKA is a structured way to learn it, not a hiring signal (named in 1 of 24 ads). Python and Linux depth rank level with it.
2. Python, every day, at tool-building and coding-interview level.
3. Observability, on-call and SRE practice.
4. Terraform and CI/CD, with GitOps.
5. Distributed systems and system design.
6. Networking and Linux internals.
7. Go.
8. Model serving and its capacity numbers (KV cache, batching, quantisation, memory sizing).
9. GPU infrastructure, threaded through all of the above: GPU scheduling (device plugin, GPU Operator, time-slicing, MIG), GPU metrics and cost, then distributed training and inference at scale. GPU and training infra appear in 5 of the 10 lab and GPU-company ads, which are the £500k employers.

## The four phases (details and gates in `docs/roadmap.md`)

| Phase | When | Target | Pay seen | Gate |
| --- | --- | --- | --- | --- |
| 0 | Holiday month | Market ready for Senior AI infra | | CKA, 4 projects, 10 applications |
| 1 | Months 2-6 | Senior AI / ML platform or GPU infra role at enterprises, fintech, GPU and AI companies | £93-182k in the ads | Offer, in a job that runs GPU or AI infra daily |
| 2 | Months 6-18 | Senior or Staff at an AI company, GPU cloud or trading-firm platform team | £180k+ base (unverified, snippet only) | Band A offer, or Staff-level scope in current role |
| 3 | Months 18-36 | Staff infrastructure at a frontier lab or top trading firm | £325-485k base in one lab ad. Total pay and trading-firm infrastructure pay unverified (no checked source) | **£500k offer** |

Most people take 2-4 years to make this climb from a Senior cloud role (my estimate, not a guarantee). The gates show early if it is slipping.

## How I learn (every lesson)

1. **Run** a working solution.
2. **Read** every field, flag and line.
3. **Explain** it in plain words. If I cannot, I open the official docs. No guessing.
4. **Break** it and read the failure.
5. **Rebuild** it from a blank file the same day, with no help.
6. **Solve a new variant cold** a week later, timed.

Worked examples are fastest for new topics. Interviews and on-call test recall without the example, so steps 5 and 6 are not optional. Before interviews, practise only cold and timed.

Rules:
- Mark every command "run" or "not run". Real stopwatch times only.
- Facts come from runs I did or sources I opened. Anything else is "not checked".
- Tests before code.
- Public or invented examples only. No L&G material, no secrets.
- No spend without my decision. Budget alarm first, destroy every evening.

## Holiday month (30 days, 9 hours a day)

Day by day: `docs/30-day-plan.md`.

| Week | Focus | Ends with |
| --- | --- | --- |
| 1 | Kubernetes core, 15 scenarios, Prometheus alert. Python daily | 15 scenarios timed |
| 2 | kubeadm, etcd, upgrade, RBAC, 2 mocks | **CKA booked for day 14 to 21, move it if mocks are under the pass mark** |
| 3 | Terraform EKS, GitHub Actions, ArgoCD, SLOs, canary, security, llama.cpp benchmark, GPU session 1 (vLLM on one GPU node) | Project 1 runs, CPU vs GPU numbers |
| 4 | Go, Linux and networking, guardrails, write-ups, CV, system design, interview questions | **10 applications on day 30** |

Daily shape: 3.5 hours main topic, 2 hours Python, 2.5 hours build, 1 hour recall. Days 7, 14, 21 and 28 are half days.

## Portfolio

| Project | Skills it proves (ad count) |
| --- | --- |
| 1. AI-ready EKS platform: Terraform, GitHub Actions, ArgoCD, canary, Prometheus and Grafana with SLOs, runbooks, IRSA, Pod Security, llama.cpp serving with a measured benchmark | Kubernetes 13, observability 12, Terraform 9, CI/CD 9, on-call 7, security 6, model serving 6 |
| 2. AI guardrails: Terraform SCPs for AI (regions, models, logging, GPU cost tags, VPC), `terraform test`, each deny proven in a sandbox | Terraform 9, security 6, governance 5, cost 4 |
| 3. Kubernetes incident playbook: 20 runnable scenarios with timed fixes | Kubernetes 13, on-call 7, networking 10 |
| 4. Python and Go infra tools with tests: pod health reporter, tag audit, benchmark tool, Go Kubernetes CLI | Python 14, Go 8 |

Each project has a README, a diagram, one-command up and down, measured numbers, and a failure-and-fix write-up.

## Finish lines

**Holiday month done (phase 0):**
1. CKA passed.
2. Projects 1-4 on GitHub, explained in 2 and 10 minutes.
3. 20 scenarios fixed cold, each under 6 minutes.
4. Benchmark with measured TTFT, p50, p95, tokens per second and memory, on CPU and on one GPU session, with cost per million tokens.
5. CV and LinkedIn written in the ads' words.
6. 30 interview questions answered without notes (at least 8 on GPU and serving), 3 system designs spoken.
7. 10 applications sent.

**Phase 1 done (months 2-6):**
1. In a role that runs GPU or AI infrastructure every day.
2. GPU scheduling (device plugin, GPU Operator, time-slicing, MIG), Kueue quotas, vLLM at scale and GPU cost reporting built and run.
3. Coding practice running in Python and Go.

**Phase 2 done (months 6-18):**
1. Coding: 2 medium problems in 45 minutes, 4 times in a row, in Python and Go.
2. 20 infrastructure system designs spoken and reviewed, at least 10 GPU-heavy.
3. Distributed systems: Raft, replication and failure modes explained, one small build.
4. Training infrastructure basics: NCCL, all-reduce needs, checkpoint storage, one 2-node run.
5. A Go Kubernetes controller with tests (idle GPU reclaimer).
6. CKS, if the quarterly recount supports it.
7. Band A offer, or Staff-level scope in the current job.

**Phase 3 done (months 18-36):**
1. Staff-level stories with scope, teams and money or GPU hours saved.
2. One merged pull request to a GPU or Kubernetes project.
3. Mock onsites passed, referrals in place.
4. **£500k total-pay offer.**

## Dynamic shift (every quarter)

Recount 20 fresh UK ads with the same skill list, then apply:

| If | Then |
| --- | --- |
| A skill is in fewer than 2 ads | Cut it |
| A skill is in 8 or more ads and I lack it | Add it next quarter |
| Interviews fail on coding or design | Move more hours to coding and design |
| Interviews fail on Kubernetes or SRE depth | More scenarios, then the CKS |
| Model serving or GPU rises to 10 or more ads | Bring the GPU run forward |
| Contract rates beat permanent pay by more than 30% after tax | Consider contracting |

## Not in scope

ML research, model training as a scientist, fine-tuning, prompt work, CUDA kernel writing, service mesh deep dives, certificates for their own sake, and spend without my decision. (Training *infrastructure*, the clusters and networks training runs on, is in scope from phase 2.)

## Tracking

`docs/tracker.md`. Daily: recall times. Sunday: what I ran, what I only read, next week's cut. Quarterly: ad recount and shift rules.
