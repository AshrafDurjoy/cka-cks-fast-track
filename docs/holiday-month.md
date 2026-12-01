# Holiday month: fast track to enterprise-job ready

Status: not run. Assumes about 5 focused hours a day, 6 days a week (30 hours a week), on the personal laptop. Rest day is a real rest day.

## Honest status of the research behind this

The 1-year trajectory in `GOAL.md` is a hypothesis, not a finding. It rests on about 8 web searches. I read snippets only and opened no source page, no sample sizes, and no real ad counts. Day 1 and 2 below turn it into evidence. If the counts disagree with `GOAL.md`, the counts win and `GOAL.md` changes.

## What this month is for

Enterprise jobs (band B, specialist contracts) ask for the same short list, so the month goes only to that list, in this order:

1. CKA passed (the gate for most platform ads).
2. Terraform EKS plus ArgoCD plus Prometheus, built and destroyed by code (Project 1 core).
3. AI guardrails module tested in a sandbox (my edge).
4. A model served on Kubernetes with measured numbers.
5. CV rewritten and first applications out.

Not this month: CKS, Go, coding-interview prep, trading-firm gate, GPU run. They start after, on the monthly scan.

## The loop for every lesson

Run a working solution, inspect every field, explain it, break it, rebuild from blank under a stopwatch, tie it to Cloud Foundation. Rebuild again 2 to 3 days later and a week later. Count only what I rebuilt from memory.

## Day 0 (before the holiday starts, 1 hour)

1. Book the CKA exam for day 24 to 26 of the month, after checking price, version and pass mark on the CNCF pages (not checked). A booked date forces the pace.
2. Follow `docs/setup-new-laptop.md`. Run `make bootstrap`, `make lab-up`, `make verify`.
3. Set an AWS budget alarm on the sandbox account before any cloud command.

## Week 1: evidence and CKA troubleshooting plus networking

| Day | Work | Done when |
| --- | --- | --- |
| 1 | Market scan: 20 UK ads (10 enterprise platform with AI, 10 AI platform or trading infra). `make ads`. Fill `docs/uk-market.md` | Counts written, and "landing zone plus AI" answered with a number |
| 2 | Open the sources of the pay figures in `GOAL.md`. Mark each "checked" or "dropped". Re-read GOAL against the counts and edit it | GOAL matches the evidence |
| 3 to 4 | Troubleshooting scenarios 01 to 06, six-step method | Each fixed from blank, timed |
| 5 to 6 | Networking: Services, DNS, Ingress, NetworkPolicy, scenarios | Each fixed from blank, timed |
| 7 | Rest, then 30 minutes redo of the week's weakest 3 scenarios | |

## Week 2: CKA cluster admin, workloads, storage

| Day | Work | Done when |
| --- | --- | --- |
| 8 to 9 | Cluster admin: kubeadm upgrade, etcd backup and restore (twice, timed), RBAC | Restore under 8 minutes, twice |
| 10 | Workloads and scheduling: Deployments, probes, taints, affinity, HPA | |
| 11 | Storage: PV, PVC, StorageClass. Helm, Kustomize, Gateway API basics | |
| 12 | CKA mock 1 | Score and failed tasks written down |
| 13 | Fix every failed task from blank | |
| 14 | Rest | |

## Week 3: Project 1 core (the enterprise proof), CKA warm-up daily

Every day starts with 45 minutes of timed CKA scenarios.

| Day | Work | Done when |
| --- | --- | --- |
| 15 to 16 | Terraform: VPC, remote state, EKS, in the sandbox. Budget alarm confirmed first | Built and destroyed by code, cost recorded |
| 17 | ArgoCD: one app synced from Git, one rollback | Rollback timed |
| 18 | Prometheus and Grafana, one alert fires and is fixed | |
| 19 | Model serving on kind: llama.cpp, then one canary rollout and rollback | TTFT, p50, p95, tokens per second, memory recorded |
| 20 | CKA mock 2. Fix failures from blank | |
| 21 | Rest | |

## Week 4: guardrails, mocks, exam, applications

| Day | Work | Done when |
| --- | --- | --- |
| 22 to 23 | AI guardrails module: SCP tests (`terraform test`), sandbox apply, one real AccessDenied per guardrail | Module tested |
| 24 | CKA mock 3. Only weak areas after | Under 2 hours, over pass mark |
| 25 to 26 | **CKA exam** | Passed, or retake date booked |
| 27 | Write the three READMEs: architecture diagram, one-command run, numbers, what broke | Each told in 2 minutes |
| 28 | CV rewritten around the edge. 10 applications matched to the day 1 counts | Applications sent |

Buffer: if the exam is missed, it moves to the next week, and the applications go ahead on schedule.

## What can slip, and what cannot

- Cannot slip: CKA date, day 1 market counts, the Terraform EKS build and destroy.
- Slips first: Prometheus alert, the canary, the guardrails module depth.
- Never traded for speed: the from-blank rebuild.

## End of month check

1. CKA passed? 2. Which scenarios can I still fix from memory after 7 days? 3. What did the ad counts say that changed the plan? 4. How many applications went out? Then run the monthly scan and choose the next 8 weeks (CKS, coding, or trading-infra gate).
