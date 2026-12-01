# GOAL v4: Top-tier UK pay, built on the Cloud Foundation edge

## One line

Become one of the highest-paid infrastructure engineers in the UK, whatever the job title says. The plan is to stack scarce, hard-to-hire-for skills on top of my enterprise Cloud Foundation base, prove them in public, and re-aim every quarter at wherever the market pays most.

## What the market says (research, 2026-12-01)

Every figure below is "snippet only": read in a search result, source page not opened. Before it drives a decision, open the source, record the sample size, and move it to `docs/uk-market.md` as "checked".

| Pay tier | Figure | Source (snippet only) | What it tells me |
| --- | --- | --- | --- |
| Senior SWE, London, base | 85k to 120k GBP | open-source.io UK Tech Salary Report 2026 | The ordinary senior band. Not the goal |
| Staff or principal SWE, London, base | 120k to 150k GBP | same | Level matters more than title |
| LLM in production (retrieval, evals, cost and latency) | premium of 10k to 25k GBP | same | Production AI skill pays on top of seniority |
| UK AI company engineers, base | 60k to 200k GBP, plus equity | generativegroup.ai UK AI Engineering Salary Guide 2026 | Startups pay in equity and variance |
| Cloud and DevOps contract day rate | 450 to 600 mid, 700 to 800+ senior | cloudcomputingjobs.co.uk 2026 | Contracting beats salary at the same skill level |
| DevSecOps / cloud security consultant | median about 705 GBP a day | same | Security plus cloud is the highest-paid common combination |
| Kubernetes Architect contract | about 1,031 to 1,086 GBP a day (5 data points) | itcontracting.com | Tiny sample. A signal, not a number to plan on |
| Jane Street, London SWE, total comp | about 252k GBP | efinancialcareers.co.uk | Quant and trading firms top the finance ladder |
| Citadel, Meta, London SWE, total comp | about 225k to 228k GBP | same | Same tier |
| Anthropic, London SWE, total comp | median about 347k, high about 470k GBP | levels.fyi | Frontier labs are the ceiling |
| OpenAI, London SWE, total comp | about 433k GBP (4 data points) | efinancialcareers.co.uk | Ceiling, tiny sample |

### What I conclude (to be tested, not assumed)

1. The pay ladder has four rungs. Rung 1 is a senior platform salary (about 90k to 130k). Rung 2 is a contract at 700 to 1,000 GBP a day in regulated sectors (roughly 150k to 220k a year at 4 to 5 days a week, before gaps and costs). Rung 3 is a staff or principal role in a quant firm, a big-tech London team, or an AI-native company (225k to 350k total comp). Rung 4 is a frontier lab (350k to 470k+ total comp).
2. Rungs 1 and 2 are reachable from my base in 6 to 12 months. Rungs 3 and 4 are mostly coding-heavy. They need systems-level depth (Linux internals, networking, performance, distributed systems) and a coding interview. Cloud Foundation work gives me the first three and a headstart in the fourth. It does not give me the coding bar, so that becomes a gated, dated plan, not a hope.
3. The scarce intersection is not "Kubernetes" (many people). It is: regulated-enterprise cloud governance, plus Kubernetes security, plus running AI inference safely and cheaply. Cloud security and DevSecOps already top the contract rates, and AI adoption in banks and insurers needs exactly that. This is the thesis, and step 0 must check it against ads.
4. Pay follows leverage: who can unblock a bank's AI programme, who owns risk, who controls spend. Title does not matter. Contract and rung-3 firms pay for risk and scarcity, not for years.

## The edge I already have

Landing zones, Control Tower, account vending, SCPs, Terraform at account scale, Transit Gateway and DNS, infrastructure CI/CD, security guardrails, cost and observability. Regulated enterprise context. Most AI infrastructure engineers lack all of it, and regulated firms need it before an AI workload goes live.

## The skill stack (what I add, in pay order)

| Layer | What | Why it pays | Proof |
| --- | --- | --- | --- |
| 1. Governance for AI at scale (my edge) | SCPs for model services, private endpoints, data boundaries, audit logging, GPU cost tags and budgets, Bedrock invocation logging | Security and governance top the contract rates. Few AI people have it | Project 2 |
| 2. Kubernetes operations and security | CKA, then CKS | Gate to most platform and architect ads. CKS is a premium signal for security-leaning roles | Certificates plus 20 timed scenarios |
| 3. Inference platform | Serve open-weights models with vLLM and llama.cpp, OpenAI-compatible API, quantisation, KV cache, batching, context and memory sizing, canary model rollout, autoscale on concurrency, cost per million tokens | LLM in production carries a 10k to 25k premium (snippet only) | Project 1 benchmark table |
| 4. GPU economics | GPU node pools, taints, device plugin, quotas, chargeback, utilisation, spot vs on-demand | GPUs are the biggest AI line item. Someone must govern them | One measured run, costed |
| 5. Delivery and reliability | Terraform modules, GitOps (ArgoCD), Prometheus and Grafana, SLOs, incident response | Named in nearly every ad | Project 1 |
| 6. Systems and code depth (gated, see Gate G) | Python tooling with tests, Linux and networking internals, one Go service or operator | Required for rung 3 and 4 interviews | Small, tested public repo |

I do not need: model training, research, prompt work, ML maths.

## The dynamic shift: how the plan changes with the market

The plan is a loop, not a list. Every 4 weeks (first Sunday of the month, 60 minutes) I re-run the market scan and decide with fixed rules.

1. Scan: pull 10 new UK ads (same split as step 0), count skills with `make ads`, and log 3 new pay data points (ad range, recruiter message, levels.fyi, contractor chat). Save to `docs/uk-market.md`.
2. Compare: for each skill in the stack, is its share of ads rising, flat or falling?
3. Decide, with these rules:
   - A skill is in 4 or more of the 10 ads for 2 scans in a row: promote it into the plan.
   - A skill is in 1 or fewer of 10 ads for 2 scans in a row: demote it to "cut".
   - A new tool appears in 3 or more ads and is not in the stack: spend 1 week on a working example, then decide.
   - Pay evidence for one track beats another by more than 20 percent with 3 or more data points: move my next 8 weeks toward it.
4. Log the decision in `docs/tracker.md`: what changed, which numbers drove it. No decision without a number.

### Three tracks, one base

All three share Phase A (CKA, serving lab, Terraform EKS, guardrails). They diverge after it, and I pick or blend them at Gate B using the scan data.

| Track | Target | Pay signal | Extra work after Phase A |
| --- | --- | --- | --- |
| A. Contract specialist | Contract Kubernetes / cloud security / AI platform for banks, insurers, government (SC clearance is a plus). Possibly via a limited company, IR35 checked | 700 to 1,000 GBP a day (snippet only) | CKS, compliance mapping (FCA, PRA operational resilience, SS1/23 model risk, DORA, EU AI Act, ISO 42001, in outline), a one-page "AI landing zone" offer |
| B. Principal / lead in regulated enterprise | Principal Platform or Head of AI Platform and governance. Permanent | 120k to 180k base plus bonus | Writing, internal design reviews, a conference talk or blog series, mentoring |
| C. Infrastructure engineer at quant, big tech or an AI company | Infrastructure or platform roles at trading firms, big tech London, AI labs | 225k to 470k total comp (snippet only) | Gate G: coding interview prep, Linux and networking internals, Python and Go, system design |

Default if the data does not decide: A for cash flow within 6 months, B for stability, C as an option kept alive with a few hours a week.

## What "top-tier" means (exit criteria)

Within 12 months:

1. CKA passed. Date: ____
2. CKS passed. Date: ____
3. Three public portfolio projects, each one-command up and down, with measured numbers (project list below).
4. A model-serving benchmark: two engines, two quantisations, TTFT, p50 and p95, tokens per second, memory, cost per million tokens, and one GPU run.
5. 30 interview questions answered out loud, plus 3 system-design talks on AI platform at enterprise scale.
6. 3 pieces of public writing (a post or a talk) that show judgement, not only commands.
7. 20 applications or recruiter conversations, matched to the ad skill counts.
8. Offer evidence: at least 2 offers or day-rate quotes in rung 2 or above, or a documented reason to switch track.
9. Comp target, to be set after the first scan: rung 2 (700 to 1,000 GBP a day equivalent, 150k+ a year) by month 9, rung 3 conversations started by month 12.

## Method (applies to every lesson)

1. Run a working solution first, on a real cluster or account.
2. Explain every field and command: what it does, why it is needed, how to check it.
3. Break it on purpose. Redo it, timed.
4. Write the lesson: scenario, solution, explanation, timed result.
5. Tie it back: where would this show up in my Cloud Foundation work?
6. Teach it: one short written explanation a stranger could follow. Teaching is the fastest check of what I do not yet understand.

## The three portfolio projects (my interview stories)

| Project | What it is | Shows |
| --- | --- | --- |
| 1. AI-ready EKS platform | Terraform builds EKS. ArgoCD deploys apps. Prometheus and Grafana watch. vLLM or llama.cpp serves a small model from a weights volume, autoscaled on concurrency, with a canary and rollback, NetworkPolicy, Pod Security, GPU budget alarm | I can run a platform that AI teams use, and cost it |
| 2. AI landing zone guardrails | Terraform: SCPs (regions, approved models, logging, GPU cost tags, VPC only), Bedrock invocation logging, VPC endpoints, `terraform test`, applied in a sandbox, deny tests with real AccessDenied | I can make AI safe to adopt in a regulated firm. My strongest differentiator |
| 3. Kubernetes incident playbook | 20 or more runnable broken-cluster scenarios, each timed | I can be on call for Kubernetes |

Each needs a README with an architecture diagram, one-command up and down, measured numbers, a "what broke and how I fixed it" section, and a "what I would change at 100x scale" section.

## Plan

Phase A, weeks 0 to 12 (about 10 hours a week). This is the existing 12-week plan: lab, CKA scenarios, CKA exam by week 5, Project 1, serving lab, Project 2, portfolio write-ups, interview prep, CV and the first 10 applications. Weekly detail stays in `docs/plan.md`.

Gate B, end of week 12. Run the market scan. Choose or blend tracks A, B and C using the decision rules above.

Phase B, weeks 13 to 24. Track-driven.

| Weeks | All tracks | Plus |
| --- | --- | --- |
| 13 to 18 | CKS, all six domains, timed scenarios | A: compliance mapping and the AI landing zone offer. B: write and publish two design posts. C: start Gate G |
| 19 to 22 | GPU run on EKS: node pool, device plugin, vLLM benchmark, cost per million tokens, torn down | A: first contract conversations. B: internal-style architecture review of Project 1. C: Python and Go repo with tests |
| 23 to 24 | Review, re-scan, update CV | Decide next 6 months from numbers |

Phase C, months 7 to 12. Deepen the chosen track, ship one open or public artifact a month, keep interviewing. Re-aim at each monthly scan.

### Gate G (only for Track C)

Open it only if two scans show rung-3 or rung-4 infrastructure ads that need coding, and I still want them. Contents: Python and Go to coding-interview level, with tests first; Linux internals (cgroups, namespaces, networking stack); one distributed-systems design a month; 2 mock interviews a month. Hard limit: 6 hours a week. If after 12 weeks I cannot solve a typical medium problem in 30 minutes, I stop Track C and say so in the tracker.

## Quality rules

- Every command in the repo was run. If not run, mark it "not run".
- A figure from a paper, blog or search snippet is "snippet only" until I open the source. All numbers above are snippet only.
- Timed results are real stopwatch times.
- Tests before code for any script (TDD).
- Exam facts (weights, pass mark, version) checked against current CNCF pages before booking.
- Nothing from L&G systems, accounts or internal docs goes into this personal repo. Public or invented examples only.
- No secrets in the repo. Private repo. Personal git identity only.
- No real money without my explicit decision. Budget alarm before any cloud build.
- Outside work: check my employment contract for side projects, contracting and moonlighting rules before Track A work starts.

## Not in scope

- Becoming an ML, LLM or AI researcher.
- Model training, fine-tuning, ML theory, prompt engineering.
- Any skill that falls under the "demote" rule above.

## Weekly and monthly review

Sunday, 15 minutes: what did I run, what did I only read, what moves next, what gets cut.
First Sunday of the month, 60 minutes: market scan, decision log, track check.

Tracked in `docs/tracker.md`.
