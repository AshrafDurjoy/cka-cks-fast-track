# 30-day holiday plan: market-ready for a higher-paying infrastructure role

About 9 hours a day, with half days on days 7, 14, 21 and 28. Goal evidence: `GOAL.md`. Real employers: `docs/employers.md`. Every command is "not run" until I run it on the personal Mac.

Month-end targets:
1. CKA sat (passed, or booked with mocks over the line).
2. Projects 1, 2 and 3 on GitHub, with measured numbers.
3. 12 applications sent: 6 Track E, 4 Track N, 2 Track T. Logged in `docs/applications.md`.
4. 5 recruiter conversations booked or done.
5. 30 interview questions answered out loud, 3 system designs spoken.

## Why this order (ad counts of 20, `docs/ad-count-2026-12.md`)

| Skill | Ads | Where in the month |
| --- | --- | --- |
| Python | 14 | 2 hours every day |
| Kubernetes | 13 | Days 1 to 16 heavy, then daily use |
| Observability | 12 | Days 5, 19 |
| Distributed systems | 11 | Days 17 to 28, one recall block in three |
| Networking, Linux | 10, 6 | Days 4, 25 |
| Terraform, CI/CD | 9, 9 | Days 17, 18 |
| Go | 8 | Day 26 (taster only, no enterprise ads ask for it) |
| On-call, SRE | 7 | Day 19 |
| Security | 6 | Day 20 |
| Model serving | 6 | Day 22 |
| Governance, cost | 5, 4 | Day 24 |
| GPU | 5 | Day 23, optional |

CKA is how I learn Kubernetes, not a hiring signal (named in 1 of 24 ads). CKS is deferred until a recount shows 5 or more ads naming it.

## Daily shape (9 hours)

| Block | Hours | What |
| --- | --- | --- |
| 1. Coding | 2.5 | One infra tool, or 4 timed problems. Tests first |
| 2. Main topic | 3 | Run the working solution, read every line, explain it, break it |
| 3. Build | 2.5 | Portfolio work, or scenario drills in weeks 1 and 2 |
| 4. Recall | 1 | Rebuild today's main topic from a blank file, no notes. Log the time |

Days 7, 14, 21 and 28 are half days (4.5 hours: recall, write-up, applications). Take short breaks every 90 minutes; at 9 hours a day, tiredness is the main risk to recall. If a day runs over, cut build time, never coding or recall.

## Week 1: Kubernetes core, market scan

| Day | Main topic | Coding | Build | Done when |
| --- | --- | --- | --- | --- |
| 1 | Lab: `make bootstrap`, `make lab-up`, `make verify`, `make selftest`. Exam aliases. Check exam facts on the Linux Foundation page and write them in `docs/tracker.md`. Pull ITJobsWatch medians for Kubernetes, Python, Go, GPU and Terraform | Setup: venv, pytest, ruff | Fix any scenario that fails selftest | Lab passes, medians recorded |
| 2 | Pods, Deployments, rollouts and rollbacks, probes, requests and limits, HPA (workload autoscaling is in the CKA curriculum) | Files, JSON, YAML, argparse | `cka/troubleshooting/09-readiness-probe`, plus `cka/workloads/` scenarios (todo) | Each under 6 minutes |
| 3 | Services, DNS, Ingress, Gateway API. Message 10 recruiters (Track E, N, T) for a short call | `subprocess` and HTTP calls | `cka/networking/01` to `04`, `07` to `10`; `cka/troubleshooting/05`, `08`, `11`, `12` | Same, recruiter list sent |
| 4 | NetworkPolicy, CNI, Linux networking: how a packet moves pod to pod, iptables, conntrack | Parse `kubectl get -o json` (`tools/python/podhealth.py`) | `cka/networking/05`, `06`, `11`; `cka/troubleshooting/13` | Same |
| 5 | Observability: kube-prometheus-stack on kind, one alert | Script that queries the Prometheus API (`tools/python/promq.py`) | Alert fires, then fixed | Screenshot in repo |
| 6 | Config, Secrets, storage, scheduling, taints, tolerations | Unhealthy pods and GPU capacity (`tools/python/podhealth.py`) | `cka/troubleshooting/14`, `15`, plus `cka/storage/` scenarios (todo) | Same |
| 7 | Half day: every week 1 scenario cold, timed | | | Times in tracker |

## Week 2: Cluster admin, CKA, first applications

| Day | Main topic | Coding | Build | Done when |
| --- | --- | --- | --- | --- |
| 8 | kubeadm lab on 2 VMs (Lima, `labs/kubeadm/`) | Tool: report nodes and restarts | Cluster up, then `cka/troubleshooting/01` to `04` (kubelet, scheduler, API server) | Cluster up |
| 9 | etcd backup and restore, static pods (`cka/cluster-admin/etcd-backup-restore.md`) | Same tool, add tests | Restore twice | Under 10 minutes |
| 10 | kubeadm upgrade: control plane, then worker. Helm and Kustomize installs, CRDs and operators, HA control plane concepts (all in the CKA curriculum) | Retry and timeout handling (`tools/python/retry.py`) | Upgrade twice, one Helm and one Kustomize install | Done twice |
| 11 | RBAC, service accounts, certificates, kubeconfig. CV v1 in the ads' words. **Application wave 1: 5 sent** (Track E and N) | Timed problems | `cka/troubleshooting/10`, plus 3 RBAC tasks | CV v1, 5 sent |
| 12 | Mock exam 1: exam simulator attempt 1 (included with the exam). Review every miss | Timed problems | Redo every missed task | Score written |
| 13 | Mock exam 2: simulator attempt 2. Weak areas only | Light | Weak-area drills | Score written |
| 14 | Half day: recall, rest | | | |
| 15 | Mock exam 3: own 2-hour timed set from the scenario folders, or drills, whichever the scores need | Timed problems | | Last two mocks at least 15 points over the pass mark |
| 16 | **Sit the CKA** if the gate holds, otherwise book day 22 and keep drilling | | | Result |

Exam facts (verified 2026-12-01, training.linuxfoundation.org CKA page): exam only $445; 2 hours; two exam attempts and two exam simulator attempts included; 12 months to schedule; based on Kubernetes v1.37; weights Troubleshooting 30, Cluster Architecture 25, Services and Networking 20, Workloads and Scheduling 15, Storage 10. Pass mark: not shown on that page, not checked.

## Week 3: Platform build (Project 1)

Cloud: personal sandbox account, budget alarm applied first, `terraform destroy` every evening.

| Day | Main topic | Coding | Build | Done when |
| --- | --- | --- | --- | --- |
| 17 | Terraform EKS: `terraform/eks-lab`, budget first | Tool: tag audit for AWS resources (boto3), tests first | Cluster up, then destroyed | Built and destroyed by code |
| 18 | CI/CD and GitOps: GitHub Actions plan and apply, ArgoCD | Tests for the tag audit | App deployed from Git | One sync, one rollback |
| 19 | Observability and on-call on EKS: SLOs, alerts, Grafana, runbook, incident write-up, canary with Argo Rollouts | Alert webhook receiver | Bad canary rolled back | Runbook written |
| 20 | Security: IRSA, Pod Security restricted, image scan in CI | Timed problems | Pipeline blocks a bad image | Same |
| 21 | Half day: Project 1 README and diagram, recall | | | Pushed to GitHub |
| 22 | Model serving: llama.cpp on kind, volume for weights, Ingress, HPA. Capacity maths: KV cache, batching, quantisation, memory sizing. Day 22 is also the fallback CKA date | Benchmark tool (TDD): time to first token, p50, p95, tokens per second | Benchmark table filled | Real numbers |
| 23 | Optional GPU session 1 (my spend decision, 2 to 4 hours): one GPU node on EKS, GPU device plugin, vLLM, same benchmark, cost per million tokens. Destroy after. If skipped, write the GPU scheduling concepts note instead | | CPU vs GPU table | Cost in `docs/gpu-spend.md` |

## Week 4: Guardrails, depth, go to market

| Day | Main topic | Coding | Build | Done when |
| --- | --- | --- | --- | --- |
| 24 | Project 2: AI guardrails in Terraform (regions, models, logging, cost tags, VPC), `terraform test` | Timed problems | Each deny proven in a sandbox | Deny logs captured |
| 25 | Linux and networking depth: processes, memory, `strace`, `tcpdump`, conntrack. Distributed systems: Raft, replication, failure modes | Timed problems | Trace one request through a node | Write-up |
| 26 | Go taster: tour, modules, errors, tests | | Go CLI that calls the Kubernetes API | Runs with tests |
| 27 | System design: 3 designs (model serving platform, multi-tenant cluster, observability pipeline), 40 minutes each, spoken | Timed problems | Recorded | 3 recordings |
| 28 | Half day: 30 interview questions out loud, no notes | | | Answered |
| 29 | Write-ups: Projects 1 to 3 READMEs, diagrams, numbers. CV v2 and LinkedIn. 8 STAR stories with numbers | | | Pushed |
| 30 | **Application wave 2: 7 more sent** (Track E, N, T). Recruiter follow-ups. Set the Phase 1 weekly routine | | | **12 sent** |

## Money (my decision, prices not checked)

- CKA exam: $445 exam only (verified 2026-12-01 on the Linux Foundation page). Cyber Week discounts were showing that day.
- EKS sandbox, days 17 to 20: budget alarm first, destroy every evening.
- GPU session 1 (day 23): optional, 2 to 4 hours, budget alarm first.

## After day 30 (Phase 1)

About 10 hours a week: interviews first, then coding to the Phase 2 gate, Go depth, GPU scheduling and Kueue. See `docs/roadmap.md`.
