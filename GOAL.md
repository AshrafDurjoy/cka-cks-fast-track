# GOAL: Top-tier UK engineering pay

## One line

Reach the top pay band for engineers in the UK, whatever the title. Get there in two moves: cash in my Cloud Foundation edge on AI platforms first, then climb to Staff-level infrastructure at the firms that pay the most. Learn only from working solutions, and only the 20% that moves pay.

## Learning goal

Learn the skills that top UK infrastructure jobs test, in this order:

1. Kubernetes operations, proven by the CKA.
2. Linux internals and networking basics.
3. Python, then Go, at coding-interview level.
4. System design for infrastructure.
5. Model serving and its capacity numbers.

My Cloud Foundation work stays the base the whole time. First target: cloud and platform teams at trading firms. Stretch target: infrastructure at frontier AI labs.

## What the market pays (research, 2026-12-01)

Source: search snippets from Levels.fyi, Glassdoor, Indeed and recruiter sites. I did not open the full pages. Levels.fyi figures are self-reported total pay (salary, bonus, stock) and lean towards big US firms.

| Band | Who | UK pay seen | What they hire on |
| --- | --- | --- | --- |
| S | Frontier AI labs (OpenAI, Anthropic, xAI), top trading firms (Citadel, Jane Street, HRT), Meta at Staff | OpenAI London median ~$518k; Meta Staff London median ~$507k; Citadel SWE London median ~£320k; Anthropic Staff+ infra £325-485k base | Coding, system design, distributed systems, infra at huge scale |
| S-T | HFT, prop trading and hedge fund infrastructure and platform teams, London | Base 80k to 450k by seniority; total 120k (associate) to 1.5m+ (MD); senior infrastructure total can reach about 1m (Selby Jennings 2026 guide, snippet only). Jane Street and Citadel Securities average salary about $266k and $244k, engineers below traders and researchers (efinancialcareers, snippet only) | Linux at scale and kernel tuning, low-latency networking, OpenStack or VMware, Terraform and Ansible, Kubernetes growing, exchange colocation, coding |
| A | Big tech Senior and Staff, hedge fund platform teams | Google Staff SRE London ad £180-198k base; hedge fund platform engineer £180k base | Same, at lower scale |
| B | Senior platform, MLOps and AI infra in enterprises and fintech; specialist contractors | £90-150k; specialist contractors £900-1,100 a day | Cloud, Kubernetes, Terraform, GitOps, AI platform |
| C | Typical cloud and platform engineers | Glassdoor London cloud engineer average ~£53k | Tools and tickets |

What this means:
1. Pay follows **level and employer**, not title. A Staff engineer at a band S firm earns 3-5 times a band B senior.
2. Band S and A firms hire through **coding and system design interviews**. They do not look at certificates.
3. My edge (landing zones, guardrails, Terraform at account scale, networking, cost) maps to their **infrastructure, cluster and SRE teams**. Anthropic's Cluster Infrastructure and OpenAI's Cloud Infrastructure ads describe cluster lifecycle, provisioning and safe upgrades across clouds, which is close to my work at a bigger scale.
4. Trading firms (HFT, prop, hedge funds) have the widest gap between salary and total pay, and infrastructure is paid near the top. Their infra ads differ from cloud ads: one sample asks for bare-metal Linux (RHEL, SLES, Ubuntu), VMware or OpenStack, BMC provisioning, Terraform and Ansible, low-latency systems in colocation data centres, and Kubernetes plus AI/ML workloads as extras (snippet only). My Terraform, networking and governance cover half of it. The gaps are bare-metal Linux depth and low-latency tuning. Risks: bonuses vary, hiring is long and selective, on-call can be heavy.
5. Band B is reachable soon with what I have plus Kubernetes and AI platform proof. Band S needs coding depth I do not yet have.

## The two moves

| Move | Target | Pay target | Time | Gate |
| --- | --- | --- | --- | --- |
| 1. Cash in | Senior AI Platform or Cloud Platform Engineer (enterprise, fintech), or a specialist contract | £110-150k, or £800-1,000 a day | Months 0-4 | Offer accepted |
| 2. Climb | Senior or Staff Infrastructure, SRE or Platform engineer at a band A or S firm | £180k+ base, total pay well above | Months 4-18 | Passed onsite at a band A or S firm |

Move 1 pays for move 2 and gives me bigger-scale stories. I can skip move 1 if move 2 interviews go well early.

## The 20% that moves pay

| Skill | Move 1 | Move 2 | Proof |
| --- | --- | --- | --- |
| Kubernetes operations (CKA) | Core | Expected baseline | CKA, 20 timed incidents |
| Terraform, EKS, GitOps, observability | Core | Expected baseline | Portfolio 1 |
| AI guardrails in a landing zone | My edge | Good story | Portfolio 2 |
| Model serving (llama.cpp, vLLM) and capacity (KV cache, batching, memory, cost per token) | Strong plus | Core for AI labs | Serving benchmark |
| Coding: Python first, then Go | Useful | **Gate** | 150 timed problems, one Go Kubernetes tool |
| System design for infrastructure | Useful | **Gate** | 20 designs written and spoken |
| Distributed systems basics (consensus, replication, failure, etcd internals) | Nice | Core | Notes plus one build |
| Trading infrastructure (Gate T): bare-metal Linux, kernel and NIC tuning, TCP and multicast basics, PTP clock sync concepts, OpenStack or VMware small lab, Ansible | Optional | **Gate for band S-T** | A tuned lab VM with before and after latency numbers, a one-page market-data and colocation explainer |
| Scale stories: impact in numbers | Core | Core | 8 STAR stories with numbers |

Cut or defer: CKS before move 1 (a small pay signal), ML theory, training, fine-tuning, prompt work, CUDA, service mesh deep dives, any tool in fewer than 2 of my counted ads.

## How I learn (every lesson)

1. **Run** a working solution.
2. **Inspect** every field, flag and line.
3. **Explain** it in plain words. If I cannot, I open the official docs. No guessing.
4. **Break** it and read the failure.
5. **Rebuild** it from memory, under a stopwatch.
6. **Tie it back** to Cloud Foundation work, and write the story line for interviews.

For coding: read a working solution to a problem pattern first, explain it, then solve 3 similar problems timed without help.

Rules:
- Mark every command "run" or "not run". Record real times only.
- Facts come from runs I did or sources I opened. Anything else is "not checked".
- Tests before code.
- Public or invented examples only. No L&G material, no secrets.
- No cloud spend without my decision. Budget alarm first, destroy after.

## Portfolio (built once, used for both moves)

| Project | What it proves |
| --- | --- |
| 1. AI-ready EKS platform: Terraform, ArgoCD, canary and rollback, Prometheus, model served from a weights volume, autoscaling, NetworkPolicy, Pod Security, budget alarm | I can run the platform AI teams use |
| 2. AI landing-zone guardrails: tested Terraform SCPs, invocation logging, VPC endpoints, each deny proven in a sandbox | I make AI safe to adopt in regulated firms |
| 3. Kubernetes incident playbook: 20 runnable scenarios with timed fixes | I can be on call |
| 4. (Move 2) A small Go Kubernetes tool or controller with tests | I write production code, not only config |

Each has a README, a diagram, one-command up and down, measured numbers, and a failure-and-fix write-up.

## Plan

### Months 0-3: move 1 (about 10 hours a week)

| Week | Focus | Done when |
| --- | --- | --- |
| 0 | Laptop lab. Count skills in 20 ads: 10 band B, 10 band A or S infra roles | Counts in `docs/uk-market.md` |
| 1-4 | CKA: incidents 01-20, networking, cluster admin, workloads, storage, mock 1 | Each incident under 6 minutes |
| 5 | CKA mocks, exam | **CKA passed** |
| 6 | EKS with Terraform, ArgoCD, canary and rollback | Built and destroyed by code |
| 7 | Serving: llama.cpp on laptop, one short vLLM GPU run | Benchmark tables filled, cost recorded |
| 8 | AI guardrails in a sandbox | Every deny proven |
| 9 | Write-ups, 8 STAR stories with numbers | Each project told in 2 and 10 minutes |
| 10-12 | CV, LinkedIn, 15 applications (band B and contracts), interviews | **Move 1 offer** |

From week 1, add 3 hours a week of coding (Python, problem patterns), so move 2 does not start from zero.

### Months 4-18: move 2 (about 8 hours a week, alongside the new job)

| Block | Focus | Done when |
| --- | --- | --- |
| Months 4-6 | Coding to interview level: 150 problems across the common patterns, timed | 2 medium problems in 45 minutes, 4 times in a row |
| Months 6-8 | Infra system design: 20 designs (multi-region cluster fleet, GPU scheduler, model serving platform, control plane, rate limiter, observability pipeline) | Each spoken in 40 minutes, recorded and reviewed |
| Months 8-10 | Go, a Kubernetes tool or controller with tests, etcd and scheduler internals | Portfolio 4 runs |
| Months 8-12 (optional, decided by the quarterly rules) | Gate T: tuned Linux lab, packet-level networking, OpenStack or VMware, Ansible. 6 hours a week | Lab demo with real before and after latency numbers |
| Months 10-18 | Referrals, applications to band A and S infra roles, mock onsites | **Move 2 offer** |

CKS fits here if band B or A ads count it.

## Dynamic shift (review every quarter)

The plan changes on evidence, not mood. Each quarter, recount skills in 20 fresh ads and check these rules:

| If | Then |
| --- | --- |
| A skill is in fewer than 2 of the 20 ads | Cut it |
| A skill is in 8 or more ads and I lack it | Add it next quarter |
| Move 1 interviews fail on coding or design | Bring move 2 coding forward |
| Move 1 interviews fail on Kubernetes depth | Add incidents and do the CKS |
| Coding reaches the target early | Start move 2 applications early |
| Contract rates beat permanent pay by more than 30% after tax | Consider contracting for move 1 |
| Band S firms stop hiring infra in London | Aim move 2 at band A |
| 3 or more trading-firm infra ads match 60% of my skills after Gate T | Aim move 2 at trading firms first, since their total pay can exceed labs |
| After 12 weeks of Gate T I cannot explain and demo kernel and network tuning | Stop Gate T and say so in the tracker |
| A new tool shows up in 5 or more AI infra ads | Run the six-step method on it once, then decide |

## Finish lines

**Move 1 ready:**
1. CKA passed.
2. Portfolios 1-3 run and explained.
3. 20 incidents under 6 minutes each.
4. Serving benchmark with measured TTFT, p50, p95, tokens per second, memory and cost per million tokens.
5. 30 interview questions answered without notes.
6. At least 80% of required skills met in 10 counted band B ads.

**Move 2 ready:**
1. Coding target met 4 times in a row.
2. 20 system designs spoken and reviewed.
3. Portfolio 4 runs.
4. 8 scale stories with numbers.
5. 3 mock onsites passed.

## Not in scope

- Becoming an ML researcher.
- Certificates for their own sake.
- Spending money without my decision.

## Tracking

`docs/tracker.md`. Every Sunday: what I ran, what I only read, coding count, next week's cut. Every quarter: recount ads and apply the shift rules.
