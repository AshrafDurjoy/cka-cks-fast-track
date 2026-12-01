# Roadmap: from enterprise cloud foundation to a top-paid UK infrastructure role

Goal and evidence: `GOAL.md`. Employers: `docs/employers.md`. Status: `todo`, `written` (files exist, not run) or `run` (run on the personal Mac or a sandbox and worked). Nothing in this repo is `run` until I run it.

## What the data says about pay and reach

| Step | Evidence | Status |
| --- | --- | --- |
| Enterprise platform pay in London: median about £87.5k (n=109), 90th percentile about £100-115k | `docs/research/pay.md` (checked) | checked |
| Ads with printed pay: Lloyds £92.7-109.1k; Wise £135-182k plus RSUs; Microsoft AI £93.5-161.8k base; OpenAI ChatGPT Infrastructure £194-280k base; Anthropic Staff £325-485k base | `docs/ad-count-2026-12.md`, `docs/research/ads.md` | checked |
| Contract medians £540-575 a day, flat to down 10-20% since 2024; platform 90th percentile £779 | `docs/research/pay.md` | checked |
| Trading-firm infrastructure pay in London | not found | gap |
| £500k total pay | exists at Staff level in labs, top trading firms and big tech, from self-reported totals only | snippet only |

Conclusion: staying in enterprise caps pay at about £100-180k. The jump is a change of employer type, in steps.

## Phases

| Phase | When | Target employers | Gate | If the gate fails |
| --- | --- | --- | --- | --- |
| 0 | Holiday month | Track E and N applications, a few Track T | CKA passed or sat, 3 projects, 12 applications, 5 recruiter conversations | Two more weeks on the weakest item, keep applying |
| 1 | Months 2 to 4 | Track E top (Wise-type fintech, bank AI platform teams), Track N (Together AI, Nscale, Isomorphic, Wayve, Faculty, Microsoft AI), Track T (G-Research, Man, DRW, XTX) | Offer 20% above current pay, with Kubernetes or AI or GPU daily | Widen to consultancies with AI practices, apply to 10 more, redo the weakest skill |
| 2 | Months 5 to 12 | In the new role: lead one platform project with measured results | 300 coding hours logged; 2 medium problems in 45 minutes four times in a row; one Staff-scope project with numbers | Move hours from new topics to coding |
| 3 | Months 12 to 36 | Track L (Anthropic, OpenAI, Google, Meta), top Track T | Onsite passed; offer; total pay confirmed on a real offer | Recount ads, re-plan, stay one more year in Track N or T |

Judgement, not sourced: prep of 120-200 hours reaches a practical SRE coding bar; 300-600 hours for Google SRE or Meta production engineer; 400-700 for lab-level coding. Labs look like 18 to 36 months via an intermediate role.

## Modules

Each module names the ad count that justifies it. GPU work appears only where it applies, because GPU appears in 5 of 20 ads, mostly labs and GPU companies.

### Phase 0: holiday month (`docs/30-day-plan.md`)

| # | Module | Why (ads of 20) | Materials | Status |
| --- | --- | --- | --- | --- |
| M01 | Lab setup (Colima, kind, one rebuild script) | foundation | `scripts/`, `labs/`, `Makefile`, `docs/START-HERE.md` | written |
| M02 | Python tools and coding practice, every day | Python 14 | `tools/`, `tools/python/` (pod health, GPU capacity, Prometheus, tag audit, alert sink, retry, benchmark, tests first) | written (tools), todo (`coding/` practice set) |
| M03 | Kubernetes troubleshooting scenarios | Kubernetes 13, on-call 7 | `cka/troubleshooting/` | written: 01-05 to convention. Needs rework: 08-15 use the old break/check/fix layout, no README sections, kubectl without `--context`. Gaps: 06, 07 |
| M04 | Networking and Linux: Services, DNS, NetworkPolicy, Ingress, Gateway API, iptables, conntrack, tcpdump | networking 10, Linux 6 | `cka/networking/` (11 scenarios) | written |
| M05 | Observability: kube-prometheus-stack, one alert fires and is fixed | observability 12 | `observability/` | todo |
| M06 | Cluster admin: kubeadm, etcd, upgrade, RBAC, certificates, Helm, Kustomize, CRDs and operators, HA control plane (all in the CKA curriculum) | Kubernetes 13 | `cka/cluster-admin/`, `labs/kubeadm/` | written (kubeadm lab, etcd note). todo: `cka/cluster-admin/` scenarios (folder has none) |
| M07 | CKA mocks and exam: 2 simulator attempts come with the exam (verified 2026-12-01), plus one own timed set. Also `cka/workloads/` and `cka/storage/` scenarios (both empty) | structure for Kubernetes | `cka/` | todo |
| M08 | Terraform EKS, remote state, budget alarm first | Terraform 9 | `terraform/eks-lab` | written |
| M09 | CI/CD and GitOps: GitHub Actions, ArgoCD, one rollback | CI/CD 9, GitOps 3 | `gitops/` | todo |
| M10 | SLOs, runbook, incident write-up, canary | on-call 7 | `observability/` | todo |
| M11 | Security: IRSA, Pod Security, image scan in CI | security 6 | `cks/` (reference) | todo |
| M12 | Model serving: llama.cpp on kind, volume for weights, Ingress, HPA, benchmark | model serving 6 | `ai-infra/` | written (Ollama), todo (llama.cpp) |
| M13 | Optional GPU session 1: one GPU node, device plugin, vLLM, cost per million tokens | GPU 5 | `ai-infra/gpu-session-1/` | todo |
| M14 | AI guardrails module in Terraform, `terraform test` | governance 5, cost 4 | `terraform/modules/ai-guardrails` | written |
| M15 | Distributed systems basics: Raft, replication, how etcd uses it | distributed systems 11 | `distsys/` | todo |
| M16 | Go taster: a small Kubernetes API CLI | Go 8 | `tools/go/` | todo |
| M17 | System design and interview pack: 30 questions out loud, 3 designs | system design 6, interview gate | `docs/interview-questions.md` | todo |
| M18 | CV, LinkedIn, 8 STAR stories, applications | exit criterion | `docs/cv-outline.md`, `docs/applications.md` | written (templates) |

### Phase 1: months 2 to 4 (about 10 hours a week alongside job search or the new job)

| # | Module | Why | Status |
| --- | --- | --- | --- |
| M19 | Coding to interview level: Python then Go, timed | coding tested nearly everywhere | todo |
| M20 | GPU scheduling on Kubernetes: device plugin, GPU Operator, time-slicing | GPU 5 | todo |
| M21 | Batch and queueing: Kueue quotas, fair share | GPU companies, labs | todo |
| M22 | Inference at scale: vLLM, KV cache, batching, autoscaling | model serving 6 | todo |
| M23 | GPU observability and cost: DCGM dashboards, idle-GPU alert, chargeback | cost 4, GPU 5 | todo |
| M24 | Interview loops for the applications that landed | all | todo |

### Phase 2: months 5 to 12

| # | Module | Why | Status |
| --- | --- | --- | --- |
| M25 | Coding gate: 2 medium problems in 45 minutes, four times in a row | labs and trading bar | todo |
| M26 | Linux internals and network stack depth | trading ads: Linux required in 5 of 6 | todo |
| M27 | System design: 20 designs, spoken and reviewed | labs and trading | todo |
| M28 | Go Kubernetes controller with tests | labs, Together AI | todo |
| M29 | Training infrastructure basics: NCCL, checkpoint storage, one 2-node run | labs | todo |
| M30 | Staff-scope project in the day job with numbers (public description only) | Track L bar | todo |

### Phase 3: months 12 to 36

| # | Module | Status |
| --- | --- | --- |
| M31 | Staff stories: scope, teams, money or hours saved | todo |
| M32 | One merged pull request to a Kubernetes or GPU project | todo |
| M33 | Mock onsites, referrals, 15 applications to Track L and top Track T | todo |

## Quarterly review

Recount 20 fresh ads from `docs/employers.md`, update `docs/ad-count-*.md`, apply the shift rules in `GOAL.md`. Update the pay table only from ads or recruiters, never from search snippets.

## Spend (all my decision, prices not checked)

| Item | When |
| --- | --- |
| CKA exam | Days 16 to 22 of the holiday month. $445 exam only, verified 2026-12-01 |
| EKS sandbox, no GPU | Week 3, destroyed nightly |
| GPU session 1 | Optional, 2 to 4 hours, budget alarm first |
| CKS exam | Only if the recount shows 5 or more ads naming it |
