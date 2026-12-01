# GOAL: Become one of the highest-paid infrastructure engineers in the UK

Built from opened sources and real employer ads, 2026-12-01. Evidence: `docs/research/synthesis.md`, `docs/ad-count-2026-12.md`, `docs/employers.md`. Anything not opened is marked "snippet only" or "judgement".

## One line

Move from enterprise Cloud Foundation to a higher-paying employer type within 12 months, then to Staff level at a frontier lab, big tech or top trading firm within 18 to 36 months. Skills come from what the ads ask for: Python, Kubernetes depth, Linux and networking, observability, Terraform and CI/CD, then model serving and GPU. I learn from working solutions and prove it by rebuilding cold.

## What the research says (and what it changes)

| Finding | Evidence | What I do |
| --- | --- | --- |
| "Landing zone plus AI" is asked for in 0 of about 41 distinct ads (two counts, 24 and 20, three ads overlap) | `docs/research/ads.md`, `docs/ad-count-2026-12.md` | Sell the edge as "Terraform, networking, security and cost at enterprise scale, applied to AI and GPU platforms" |
| Regulated-AI demand is real (BoE/FCA 2026 survey, SS1/23), but no pay premium found, and much governance hiring is risk and compliance | `docs/research/enterprise-ai.md` | Guardrails project stays as a proof piece, not the headline |
| Enterprise pay is capped: London platform median about £87.5k, 90th percentile about £100-115k. Contract medians £540-575 a day, flat to down 10-20% since 2024. £900-1,100 a day is unsupported | `docs/research/pay.md` | Do not plan on contracting. Move employer type instead |
| The big pay step is employer type, 2 to 4 times. Lab ads: £194-485k base. Trading-firm infrastructure pay: not found | `docs/research/pay.md` | Target Tracks N, T and L (below). Ask recruiters for trading-firm numbers |
| Coding is tested almost everywhere | `docs/research/hiring-bar.md` | Python every day from day 1 |
| Biggest gaps in both counts: Python (14 ads in each), Kubernetes depth (13 of 20), Go (7 to 8), Linux and networking, distributed systems | both ad counts | These come before certificates |
| CKA or CKS is named in 1 of 24 ads | `docs/research/ads.md` | CKA is a structured way to learn Kubernetes, not a hiring signal. CKS deferred |

## Four employer tracks (real employers in `docs/employers.md`)

| Track | Who | Pay seen in ads | Asked for most | Reachable |
| --- | --- | --- | --- | --- |
| E: enterprise and regulated finance | Lloyds, Barclays, LSEG, Morgan Stanley, Goldman, Wise, Ki, Capgemini | £93-182k base, top end at fintech with equity | Python, Kubernetes, Terraform, CI/CD, observability, audit evidence | Now (months 1 to 4) |
| N: neoclouds and AI companies | Together AI, Nscale, Wayve, Isomorphic Labs, Faculty, Microsoft AI | £93.5-161.8k base (Microsoft AI, IC5) | Kubernetes, Terraform, Python, Go, distributed systems, some GPU | Judgement: about 12 months |
| T: trading firms and hedge funds | G-Research, XTX, QRT, Man, DRW, Jump, Squarepoint, Tower, Jane Street | not found | Python, Linux internals, networking, Ansible, Kubernetes, HPC | Judgement: selective, 12 months |
| L: frontier labs and big tech | Anthropic, OpenAI, Microsoft AI, Google, Meta | Anthropic Staff £325-485k and £325-390k base | Kubernetes internals at fleet scale, distributed systems, software-engineer-level coding | Judgement: 18 to 36 months, via a Track N or T role |

£500k total pay exists only at Staff level in Track L and top Track T firms. It is not a 12-month promise. Self-reported totals (levels.fyi, snippet only) are equity-heavy and are not cash I can plan on.

## Phases (details, gates and modules in `docs/roadmap.md`)

| Phase | When | Target | Gate |
| --- | --- | --- | --- |
| 0 | Holiday month | Market ready for Tracks E and N, stretch applications to T | CKA passed or sat, 3 projects on GitHub, 12 applications, 5 recruiter conversations |
| 1 | Months 2 to 4 | Interviews, first senior offer at a higher-paying employer (Track E top, N or T) | Offer at least 20% above current pay, in a role with Kubernetes or AI or GPU in daily scope |
| 2 | Months 5 to 12 | Do the job, build Staff-level scope, close the coding gap | 300 hours of coding logged, 2 medium problems in 45 minutes four times in a row, one Staff-scope project with numbers |
| 3 | Months 12 to 36 | Staff at a Track L or top Track T employer | Onsite passed. Offer. Total pay checked against a real offer letter, not a website |

Most people take 2 to 4 years to make this climb from a Senior cloud role (judgement, not a guarantee). The gates show early if it is slipping.

## Learning goal, in order

1. Python at tool-building and interview level, every day (14 ads).
2. Kubernetes operations and internals (13 ads). The CKA is the structure for this.
3. Observability, on-call and SRE practice (12 and 7 ads).
4. Linux internals and networking (10 and 6 ads), and distributed systems (11 ads).
5. Terraform, CI/CD and GitOps (9, 9 and 3 ads). Already partly mine.
6. Go (8 ads, none in enterprise ads). Taster in month 1, depth in Phase 1 and 2.
7. Model serving and capacity maths: KV cache, batching, quantisation, memory sizing (6 ads).
8. GPU infrastructure: scheduling, metrics, cost (5 of 20 ads, mostly labs and GPU companies). One real GPU session in month 1 as an optional spend decision, more in Phase 1 and 2.

## How I learn (every lesson)

1. **Run** a working solution.
2. **Read** every field, flag and line.
3. **Explain** it in plain words. If I cannot, open the official docs. No guessing.
4. **Break** it and read the failure.
5. **Rebuild** it from a blank file the same day, no help.
6. **Solve a new variant cold** a week later, timed.

Worked examples are fastest to start. Exams and interviews test recall without the example, so steps 5 and 6 are not optional. Before interviews, practise only cold and timed.

Rules:
- Mark every command "run" or "not run". Real stopwatch times only.
- Facts come from runs I did or sources I opened. Anything else is "not checked".
- Tests before code.
- Public or invented examples only. No L&G material, no secrets. Personal git identity.
- No spend without my decision. Budget alarm first, destroy every evening.

## Holiday month (30 days)

Day by day: `docs/30-day-plan.md`. About 7 hours a day, 6 days a week, rest on days 7, 14, 21 and 28 (half days). Reason: the recall work needs rest, and burnout kills a 30-day sprint.

| Week | Focus | Ends with |
| --- | --- | --- |
| 1 | Kubernetes core, troubleshooting, networking, observability. Python daily. Market scan and recruiter outreach | 15 scenarios timed |
| 2 | Cluster admin, RBAC, mocks. CV v1. Application wave 1 | **CKA sat between days 16 and 22**, only if the last two mocks are 15 points over the pass mark |
| 3 | Terraform EKS, CI/CD, ArgoCD, SLOs, security, model serving, optional GPU session | Project 1 runs, with numbers |
| 4 | Guardrails, Linux and distributed systems, Go taster, system design, write-ups, CV v2. Application wave 2 | **12 applications and 5 recruiter conversations by day 30** |

Daily shape: 2 hours coding, 2.5 hours main topic, 1.5 hours build, 1 hour recall.

## Portfolio (each: README, diagram, one-command up and down, measured numbers, failure write-up)

| Project | Skills it proves (ads of 20) |
| --- | --- |
| 1. AI-ready EKS platform: Terraform, GitHub Actions, ArgoCD, canary, Prometheus and Grafana with SLOs, runbook, IRSA, Pod Security, llama.cpp serving with a measured benchmark | Kubernetes 13, observability 12, Terraform 9, CI/CD 9, on-call 7, security 6, model serving 6 |
| 2. Guardrails module: Terraform SCPs for AI services (regions, models, logging, GPU cost tags, VPC), `terraform test`, each deny proven in a sandbox | Terraform 9, security 6, governance 5, cost 4. This is where my current job helps |
| 3. Kubernetes incident playbook: 20 runnable scenarios, timed fixes | Kubernetes 13, on-call 7, networking 10 |
| 4. Python and Go tools with tests: pod health reporter, tag audit, benchmark tool, Go Kubernetes CLI | Python 14, Go 8 |

## Dynamic shift (every quarter)

Recount 20 fresh UK ads from the employers in `docs/employers.md` with the same skill list, then apply:

| If | Then |
| --- | --- |
| A skill is in fewer than 2 ads | Cut it |
| A skill is in 8 or more ads and I lack it | Add it next quarter |
| CKS or CKA is named in 5 or more ads | Take the CKS |
| Interviews fail on coding or design | Move more hours to coding and design |
| Interviews fail on Kubernetes or SRE depth | More scenarios, then the CKS |
| Model serving or GPU is in 10 or more ads | Bring the GPU work forward |
| A recruiter gives real trading-firm infrastructure pay | Re-rank Track T |
| Contract rates beat permanent pay by more than 30% after tax and gaps | Consider contracting |

## Exit criteria

1. CKA passed. Date: ____
2. Three projects on GitHub (1, 2 and 3), explained in 2 and 10 minutes.
3. 12 applications sent, matched to the ad skill counts, logged in `docs/applications.md`.
4. First senior offer at a higher-paying employer (Phase 1 gate).
5. Coding gate met (Phase 2 gate).
6. Staff-level offer in Track L or top Track T. Date: ____

## Not in scope

ML research, model training as a scientist, fine-tuning, prompt work, CUDA kernel writing, service mesh deep dives, certificates for their own sake (CKS deferred until the recount asks for it), and spend without my decision. Training infrastructure (clusters, networks) is in scope from Phase 2.

## Not yet verified (do these before relying on the plan)

- ITJobsWatch medians for Kubernetes, Python, Go and GPU against a Terraform baseline.
- One recruiter conversation per track, to get trading-firm and neocloud pay.
- Twenty more trading-firm ads and ten more bank and insurer ads.
- CKA pass mark (not on the CKA page; check the Candidate Handbook). Fee $445, 2 hours, two attempts, two simulator attempts and Kubernetes v1.37 were verified on 2026-12-01.

## Tracking

`docs/tracker.md`. Daily: recall times. Sunday: what I ran, what I only read, next week's cut. Quarterly: ad recount and shift rules.
