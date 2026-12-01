# Study plan

> Status: superseded for the holiday month by `docs/30-day-plan.md`. This 10-hours-a-week plan applies from month 2 on, after the CKA, with the Phase 1 and 2 modules in `docs/roadmap.md`.

Assumption: about 10 hours a week (5 weekday sessions of 1 hour, 5 hours at the weekend). Change the dates, keep the order. No exam date is set yet.

Each session: see the working fix, explain it, break it, redo it timed. Log times in `docs/tracker.md`.

| Week | Focus | What to do | Done when |
| --- | --- | --- | --- |
| 0 | Setup | `docs/START-HERE.md`. Verify the exam facts on the CNCF pages. Book nothing yet | `make verify` and `make selftest` pass |
| 1 | CKA troubleshooting 1 | Scenarios 01-04. Learn `describe`, `logs --previous`, events, `rollout status`. Set the exam aliases from `docs/cheatsheet.md` | Each scenario fixed in under 5 minutes, from memory |
| 2 | CKA troubleshooting 2, networking | Scenarios 05-07. Services, endpoints, DNS, NetworkPolicy, Ingress | Same, plus write 5 new broken states of your own |
| 3 | Cluster admin | etcd backup and restore, kubeadm upgrade on a VM lab, RBAC, certificates | Backup and restore done twice, timed |
| 4 | Workloads, scheduling, storage | Deployments, probes, requests, taints, affinity, PV and PVC, StorageClass | 10 timed tasks |
| 5 | Terraform and EKS | `terraform/eks-lab` in a sandbox account. Budget alarm first. Destroy after | Cluster built and destroyed by code, cost noted |
| 6 | CKA mock exams | 3 mocks, 2 hours each, official docs only | Over the pass mark on 2 of 3. Then book the CKA |
| 7 | AI on Kubernetes, stage 1 and 2 | `ai-infra/stage1-ollama`, then HPA, RBAC, Pod Security, Ingress | Numbers filled in the stage 1 README |
| 8 | GitOps and observability | ArgoCD or Flux, Prometheus, Grafana, one alert | One app synced, one rollback, one alert fixed |
| 9-10 | CKS | Six domains. Trivy, AppArmor, seccomp, audit logs, NetworkPolicy, Pod Security. Needs a valid CKA first | 8 timed scenarios per domain |
| 11 | AI guardrails | Landing zone controls for AI in a sandbox: SCP examples, private endpoints, logging, tagging, GPU budgets, written as Terraform | One module, tested |
| 12 | CKS mocks and job search | 3 mocks. CV rewrite. 10 applications | Exit criteria in `GOAL.md` |

Order follows the CKA weights: troubleshooting 30, cluster admin 25, networking 20, workloads 15, storage 10. Verify those against the CNCF page.

## Rules for every week

- Mark each command "run" or "not run".
- Do not edit a test or check to make it pass without writing down what you changed and why.
- Friday: 15 minutes. What did I run, what did I not, what moves next week.
