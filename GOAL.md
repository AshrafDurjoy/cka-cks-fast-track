# GOAL: Build the whole personal course

## One line

Use my Cloud Foundation role as the edge. Add Kubernetes and AI platform skills on top, so I become the cloud platform engineer who can run AI workloads safely at enterprise scale. Not an ML, LLM or AI researcher.

## The edge I already have

From my Cloud Foundation work: landing zones, Control Tower, account vending, SCPs, Terraform at account scale, networking (Transit Gateway, DNS), CI/CD for infrastructure, security guardrails, cost and observability.

Most AI engineers do not have this. Regulated firms (banks, insurers) need it before any AI workload can go live.

## The augmentation (what I add)

| Layer | Add | Why it pays |
| --- | --- | --- |
| Kubernetes | CKA, then CKS | Proves I can run the platform workloads sit on |
| AI platform | Serve a model on Kubernetes, GPU scheduling, scaling | I understand what the AI team needs from the platform |
| AI guardrails | Landing zone controls for AI: SCPs for model services, private endpoints, data boundaries, audit logging | Where my current role gives me a head start (my inference, to verify in job ads) |
| AI cost control | GPU quotas, budgets, tagging, chargeback | GPUs are expensive. Someone must govern them |
| Delivery | GitOps (ArgoCD or Flux), Terraform modules, Python tooling | Named in most UK platform ads |

I do not need: model training, research, prompt work, or deep ML maths.

## Target roles (to check against real ads)

1. Senior Cloud Platform / Platform Engineer, enterprise, with AI workloads in scope.
2. AI / ML Platform Engineer (infrastructure side, not modelling).
3. Cloud security or governance lead for AI adoption.
4. Later, optional: infrastructure roles at large AI companies. These are mostly coding-heavy Staff roles, so they are a stretch, not the plan.

## Method (applies to every lesson)

1. Show a working fix first. Run it on a real cluster or account.
2. Explain every field and command: what it does, why it is needed, how to check it.
3. Break it on purpose. Redo it, timed.
4. Write the lesson: scenario, solution, explanation, timed result.
5. Tie it back: where would this show up in my Cloud Foundation work?

## Steps

| Step | Deliverable | Done when |
| --- | --- | --- |
| 0 | Count skills in 10 real UK ads: 5 enterprise platform roles that mention AI, 3 AI platform roles, 2 frontier-lab roles | `docs/uk-market.md` uses my counts, and says whether "landing zone plus AI" is really asked for |
| 1 | Lab: Colima + kind, 3 nodes, one script to rebuild | Lab rebuilds from scratch |
| 2 | CKA, in weight order: troubleshooting, cluster admin, networking, workloads, storage | 10+ run and timed scenarios per domain |
| 3 | Terraform: EKS cluster, VPC, remote state, reusable modules | Cluster built and destroyed by code |
| 4 | GitOps with ArgoCD or Flux | One app synced, one rollback done |
| 5 | Observability: Prometheus, Grafana, alerts | One alert fires and is fixed |
| 6 | CKS, all six domains | 8+ run and timed scenarios per domain |
| 7 | AI on Kubernetes, platform view: serve a small model, volume for weights, Ingress, HPA, NetworkPolicy, Pod Security | Runs from one command, with measured numbers |
| 8 | AI guardrails in a landing zone: SCP examples, private endpoints, logging, tagging, GPU budgets | Written as Terraform, tested in a sandbox account |
| 9 | GPU on a cloud cluster: node pool, taints, device plugin, cost per hour | Run once, torn down, cost recorded. Budget alarm first |
| 10 | Mock exams | 3 CKA and 3 CKS, each under 2 hours, over the pass mark |
| 11 | Optional: Python tooling with tests, small Go operator | Only if step 0 shows ads asking for it |

## Quality rules

- Every command in the repo was run. If not run, mark it "not run".
- A figure from a paper, blog or search snippet is "snippet only" until I open the source.
- Timed results are real stopwatch times.
- Tests before code for any script (TDD).
- Exam facts (weights, pass mark, version) checked against current CNCF pages before booking.
- Nothing from L&G systems, accounts or internal docs goes into this personal repo. Use public or invented examples only.
- No secrets in the repo. Private repo. Personal git identity only.

## Exit criteria

1. CKA passed. Date: ____
2. CKS passed. Date: ____
3. One AI-on-Kubernetes project with a README, one-command run and measured numbers.
4. One landing-zone-for-AI guardrails module, tested in a sandbox.
5. CV rewritten around the edge: "enterprise cloud foundation plus Kubernetes plus AI platform".
6. 10 applications sent, matched to the ad skill counts.

## Not in scope

- Model training, research, ML theory.
- Anything that needs real money without my explicit decision.
- Steps nobody asks for in the ads I counted. Cut them.

## Progress

Tracked in `docs/tracker.md`. Review every Sunday: what was run, what was not, what moves next.
