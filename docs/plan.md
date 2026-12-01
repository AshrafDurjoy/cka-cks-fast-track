# Course plan

The goal is in `GOAL.md`. This file is the order of work, what each step produces, and where it lives. Every item is `not run` until you run it on your laptop.

## Order and why

Step 0 comes first because it can cut later steps. Steps 1 and 2 are the base for everything else. Cloud steps (3, 8, 9) come after the local ones so you only spend money on things you already understand locally.

| Step | What | Where | Entry point | Cost |
| --- | --- | --- | --- | --- |
| 0 | Count skills in 10 real UK ads | `market/`, `docs/uk-market.md` | `make ads` | Free |
| 1 | Lab: Colima + kind, 3 nodes, one-script rebuild | `labs/` | `make lab-rebuild` | Free |
| 1b | kubeadm lab on Lima (upgrade, etcd, kubelet, AppArmor, Falco) | `labs/kubeadm/` | `make kubeadm-up` | Free |
| 2 | CKA, 55 scenarios in weight order | `cka/` | `make next T=cka`, `make drill S=...` | Free |
| 3 | Terraform: remote state, VPC, EKS, reusable modules | `terraform/` | `terraform/envs/eks-lab/README.md` | Paid, estimate 0.25 to 0.35 USD/hour while up (EKS control plane, NAT, 2 small nodes). Check with infracost. Not run. |
| 4 | GitOps with ArgoCD: sync and rollback | `platform/gitops/` | `platform/gitops/README.md` | Free (kind) |
| 5 | Observability: Prometheus, Grafana, one alert fired and fixed | `platform/observability/` | `platform/observability/README.md` | Free (kind) |
| 6 | CKS, 48 scenarios across 6 domains | `cks/` | `make cks-up`, `make next T=cks` | Free |
| 7 | AI on Kubernetes, platform view | `ai-infra/` | `make -C ai-infra up` | Free (kind, CPU) |
| 8 | AI guardrails in a landing zone, as Terraform | `terraform/modules/ai-guardrails/` | `terraform/envs/ai-guardrails-sandbox/README.md` | Near zero, sandbox account. Not run. |
| 9 | GPU node group on EKS, cost recorded | `terraform/envs/gpu-lab/` | its README, budget alarm first | Paid, GPU hourly. Not run. Needs your explicit go. |
| 10 | Mock exams: 3 CKA, 3 CKS | `mocks/` | `mocks/README.md` | Free |
| 11 | Optional: Python tooling with tests, small Go operator | `tools/` (done as course tooling) | `make test` | Free. Go operator only if step 0 says so. |

## Suggested calendar

Assumes about 8 to 10 hours a week. Adjust in the Sunday review, not mid-week.

| Week | Main work | Side work |
| --- | --- | --- |
| 1 | Bootstrap laptop, step 1, step 0 (open and save 10 ads) | kubectl speed drills from `docs/cheatsheet.md` |
| 2 | CKA troubleshooting 01-06 | Read conventions, run `make test` |
| 3 | CKA troubleshooting 07-12, kubeadm lab up | |
| 4 | CKA cluster-admin 01-11 | |
| 5 | CKA networking 01-11 | |
| 6 | CKA workloads and storage | |
| 7 | CKA mock 1 and 2, redo slowest 10 scenarios | Book CKA once both mocks are over 66% under 2 hours |
| 8 | CKA mock 3, sit CKA | |
| 9 | Step 4 GitOps, step 5 observability | |
| 10 | Step 7 AI on Kubernetes | |
| 11 | CKS microservice vulns, supply chain | |
| 12 | CKS runtime, cluster setup | |
| 13 | CKS cluster hardening, system hardening | |
| 14 | CKS mocks 1 to 3, sit CKS | |
| 15 | Step 3 EKS (one session, destroyed same day) | Step 8 guardrails module tests |
| 16 | Step 8 in sandbox account, step 9 GPU (only with your go) | CV rewrite |
| 17+ | Applications, matched to step 0 counts | |

## Daily loop (one scenario)

1. `make next T=cka` to pick the next scenario by exam weight.
2. Read its README Solution and run it. Read the Explanation.
3. `make drill S=<path>`. The clock runs from setup to a passing verify. The time lands in `docs/timings.csv`.
4. Change `Status: not run` to `Status: run YYYY-MM-DD` in that README. Commit.

## Sunday review

Use `docs/weekly-review.md`. Run `make report`. Record what was run, what was not, and what moves next. Cut any step that step 0 says nobody asks for.

## Rules that apply everywhere

See `docs/conventions.md`. Short version: nothing counts until it is run, real stopwatch times only, tests before code, no employer material, no secrets, personal git identity.
