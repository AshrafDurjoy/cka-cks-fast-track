# Course plan

> Status: order of work and entry points only. Goal, phases and dates are in `GOAL.md`, `docs/roadmap.md` and `docs/30-day-plan.md`. If this file disagrees with them, they win.

The goal is in `GOAL.md`. This file is the order of work, what each step produces, and where it lives. Every item is `not run` until you run it on your laptop.

## Order and why

Follows `GOAL.md`. Market ready first (CKA, flagship, guardrails module, CV), then CKS while applying. Free local work before any paid cloud step.

| GOAL step | What | Where | Entry point | Cost |
| --- | --- | --- | --- | --- |
| 0 | Count skills in 10 real UK ads | `market/`, `docs/uk-market.md` | `make ads` | Free |
| 1 | Lab: Colima + kind, plus kubeadm on Lima | `labs/`, `labs/kubeadm/` | `make lab-rebuild`, `make kubeadm-up` | Free |
| 2 | CKA core 25 first (`docs/cka-core.md`), then the rest | `cka/` | `make next T=cka`, `make drill S=...` | Free |
| 3 | CKA mocks, then sit CKA | `mocks/` | `mocks/README.md` | Exam fee |
| 4 | Flagship part 1: model on kind, measured | `ai-infra/` | `make -C ai-infra up` | Free |
| 5 | Flagship part 2: ArgoCD rollback, Prometheus alert | `platform/gitops/`, `platform/observability/` | their READMEs | Free |
| 6 | Terraform EKS, flagship on EKS once | `terraform/envs/eks-lab/` | its README | Paid, estimate 0.25 to 0.35 USD/hour (EKS control plane, NAT, 2 small nodes). Check with infracost. Not run. |
| 7 | AI guardrails module, sandbox run | `terraform/modules/ai-guardrails/`, `terraform/envs/ai-guardrails-sandbox/` | its README | Near zero. Not run. |
| 8 | CV, 5 stories, applications | `docs/cv-outline.md`, `docs/applications.md` | | Free |
| 9 | CKS, 48 scenarios, mocks | `cks/`, `mocks/` | `make cks-up`, `make next T=cks` | Exam fee |
| 10 | Optional GPU node group | `terraform/envs/gpu-lab/` | its README, budget alarm first | Paid GPU hourly. Needs your explicit go. |

## Suggested calendar

Assumes 8 to 10 hours a week. Adjust in the Sunday review, not mid-week.

| Week | Work |
| --- | --- |
| 1 | Bootstrap laptop, `make test`, step 1 lab, step 0 ads |
| 2 to 3 | CKA core: troubleshooting |
| 4 | CKA core: cluster admin |
| 5 to 6 | CKA networking, workloads, storage; redo slowest 10 |
| 7 to 8 | CKA mocks, sit CKA |
| 9 | Flagship part 1 (ai-infra) |
| 10 | Flagship part 2 (GitOps, observability) |
| 11 | EKS once, guardrails module tests |
| 12 | Guardrails sandbox run, CV, stories, first 5 applications |
| 13 to 18 | CKS while applying |

## Daily loop (one scenario)

1. `make next T=cka` to pick the next scenario by exam weight.
2. Read its README Solution and run it. Read the Explanation.
3. `make drill S=<path>`. The clock runs from setup to a passing verify. The time lands in `docs/timings.csv`.
4. Change `Status: not run` to `Status: run YYYY-MM-DD` in that README. Commit.

## Sunday review

Use `docs/weekly-review.md`. Run `make report`. Record what was run, what was not, and what moves next. Cut any step that step 0 says nobody asks for.

## Rules that apply everywhere

See `docs/conventions.md`. Short version: nothing counts until it is run, real stopwatch times only, tests before code, no employer material, no secrets, personal git identity.
