# 30-day holiday plan: enterprise AI infrastructure job

9 hours a day. Built from the 20-ad count in `docs/ad-count-2026-12.md`.
Goal by day 30: CKA passed, 2 portfolio projects running, CV rewritten in the ads' words, 10 applications sent.

## Why this order

| Skill | Ads (of 20) | Days spent |
| --- | --- | --- |
| Python | 14 | Every day, 2 hours |
| Kubernetes | 13 | Days 1-14 heavy, then daily use |
| Observability | 12 | Days 5, 16-17 |
| Distributed systems | 11 | 1 hour a day, days 15-28 |
| Networking | 10 | Days 4, 24 |
| Terraform, CI/CD | 9 | Days 15-16, 19 |
| Go | 8 | Days 22-23 |
| On-call / SRE | 7 | Days 17-18 |
| Model serving | 6 | Days 20-21 |

## The daily shape (9 hours)

| Block | Hours | What |
| --- | --- | --- |
| 1. Main topic | 3.5 | Run the working solution, read every line, explain it, break it |
| 2. Python | 2 | One infra tool or 3 timed problems. Tests first |
| 3. Build | 2.5 | Portfolio work, or scenario drills in weeks 1-2 |
| 4. Recall | 1 | Rebuild today's main topic from a blank file, no notes. Log the time |

Rest: day 7, 14 (after the exam), 21 and 28 are half days (4 hours, recall and write-up only). Nine hours for 30 days straight is a burnout risk, and the recall works better with rest.

## Week 1: Kubernetes core (CKA part 1)

| Day | Main topic | Python | Build | Done when |
| --- | --- | --- | --- | --- |
| 1 | Lab setup: `make bootstrap`, `make lab-up`, `make verify`, `make selftest`. Exam aliases. Check exam facts on CNCF pages. Book the CKA for day 14 | Setup: venv, pytest, ruff | Fix any scenario that fails selftest | Lab passes, exam booked |
| 2 | Pods, Deployments, rollouts, probes, requests and limits | Files, JSON, YAML, CLI with argparse | Scenarios 01, 03, 04, 09 | Each under 6 min |
| 3 | Services, DNS, Ingress | `subprocess` and HTTP calls | Scenarios 02, 08, 11, 12 | Same |
| 4 | NetworkPolicy, CNI, how a packet moves pod to pod | Parse `kubectl get -o json` | Scenarios 06, 13. Install Calico if 06 fails | Same |
| 5 | Observability: kube-prometheus-stack on kind, one alert. GPU metric names from DCGM exporter (utilisation, memory, XID errors) and an idle-GPU alert rule | Script that queries the Prometheus API | Alert fires, then fixed | Alert screenshot in repo |
| 6 | Config, Secrets, storage, scheduling, taints. GPU scheduling concepts: device plugin, extended resources, why GPUs are whole numbers | Kubernetes Python client: list unhealthy pods, and GPU requests vs capacity per node | Scenarios 05, 14, 15 | Same |
| 7 | Half day: all 15 scenarios cold, timed | | | Times in tracker |

## Week 2: Cluster admin, then the exam (CKA part 2)

| Day | Main topic | Python | Build | Done when |
| --- | --- | --- | --- | --- |
| 8 | kubeadm lab on 2 VMs (Multipass or Lima): install a cluster | Tool: report nodes and pod restarts | Write scenarios 16-17 | Cluster up |
| 9 | etcd backup and restore, static pods | Same tool, add tests | Restore twice, timed | Under 10 min |
| 10 | kubeadm upgrade: control plane, then worker | Retry and timeout handling | Scenarios 18-20 | Upgrade done twice |
| 11 | RBAC, service accounts, certificates, kubeconfig | Timed problems | Scenario 10, plus 3 RBAC tasks | Same |
| 12 | Mock exam 1 (2 hours), review every miss | Timed problems | Redo every missed task | Score written |
| 13 | Mock exam 2, weak areas only | Light | Weak-area drills | Score over pass mark |
| 14 | **Sit the CKA.** Half day after | | | Result |

## Week 3: Enterprise AI platform (Project 1)

Cloud: personal sandbox account, budget alarm applied first, `terraform destroy` every evening.

| Day | Main topic | Python | Build | Done when |
| --- | --- | --- | --- | --- |
| 15 | Terraform EKS: `terraform/eks-lab`, budget first | Tool: tag audit for AWS resources (boto3) | Cluster up, then destroyed | Built and destroyed by code |
| 16 | CI/CD and GitOps: GitHub Actions plan and apply, ArgoCD | Tests for the tag audit | App deployed from Git | One sync, one rollback |
| 17 | Observability on EKS: SLOs, alerts, Grafana dashboard | Alert webhook receiver | One alert fires and resolves | Dashboard in repo |
| 18 | On-call: runbooks, incident write-up, canary with Argo Rollouts | Timed problems | Bad canary rolled back by itself | Runbook written |
| 19 | Security: IRSA, Pod Security restricted, image scanning in CI | Timed problems | Pipeline blocks a bad image | Same |
| 20 | Model serving: llama.cpp on kind behind a Service, volume for weights. Make the manifests GPU-ready (`nvidia.com/gpu` limit, toleration, node selector) | Benchmark script (TDD): TTFT, p50, p95, tokens per second | Benchmark table filled | Real numbers |
| 21 | **GPU session 1** (your spend decision, 2-4 hours): one GPU node on EKS, NVIDIA GPU Operator, vLLM, same benchmark, cost per million tokens. Destroy after. Then serving concepts write-up (KV cache, batching, quantisation, memory sizing) | | GPU vs CPU table | Cost in `docs/gpu-spend.md` |

Each day of weeks 3-4: 1 hour of distributed systems (replication, consensus, Raft, how etcd uses it, failure modes) instead of the recall block, plus 20 minutes of recall.

## Week 4: Close the gaps, then go to market

| Day | Main topic | Python | Build | Done when |
| --- | --- | --- | --- | --- |
| 22 | Go basics: tour, modules, errors, tests | | Go CLI that calls the Kubernetes API | Runs with tests |
| 23 | Go: client-go, informers, a tiny controller idea | | Extend the CLI | Same |
| 24 | Linux and networking: processes, memory, `strace`, `tcpdump`, iptables, conntrack | Timed problems | Trace one request through a node | Write-up |
| 25 | Project 2: AI guardrails in a sandbox, `terraform test` | Timed problems | Each deny proven | AccessDenied logs |
| 26 | Portfolio write-ups: READMEs, diagrams, measured numbers | | Projects 1-3 polished | Push to GitHub |
| 27 | CV and LinkedIn in the ads' words: Python, Kubernetes, observability, Terraform, CI/CD, distributed systems, AI platform | | 8 STAR stories with numbers | CV done |
| 28 | Half day: 30 interview questions out loud | | | Answered without notes |
| 29 | System design: 3 designs (model serving platform, multi-tenant cluster, observability pipeline) | Timed problems | Spoken, 40 min each | Recorded |
| 30 | 10 applications. Enterprise and fintech first (Wise, Lloyds, insurers, consultancies), plus 2 stretch roles | | | **10 sent** |

## Money (your decision)

- CKA exam fee. Check the current price on the Linux Foundation site.
- EKS sandbox, days 15-19. Budget alarm at $50 is set in `terraform/eks-lab`. Destroy every evening.
- No GPU run this month. Serving runs on the laptop.

## After day 30

Back to about 10 hours a week: interviews, then the CKS, more Go, and move 2 in `GOAL.md`.
