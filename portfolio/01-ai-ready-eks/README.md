# Project 1: AI-ready Kubernetes platform

Status: not run. Built from lessons in this repo; numbers below are empty until real runs fill them.

## What it proves

A platform a team could deploy an AI service onto on day one: infrastructure as code, GitOps delivery with canary and rollback, SLOs with alerts and a runbook, least-privilege identity and Pod Security, and a model server with a measured benchmark.

## Diagram

```
 developer --PR--> GitHub Actions --(OIDC, no keys)--> AWS (Terraform: VPC, EKS, budget alarm)
      |                 |  build, Trivy scan, push by digest
      v                 v
   git repo ------> Argo CD (app of apps) ----> cluster
                                                  |-- demo-web  (Argo Rollouts canary, analysis on error rate)
                                                  |-- llama.cpp model server (+ HPA, PVC for weights)
                                                  |-- kube-prometheus-stack (SLO burn-rate rules -> Alertmanager -> runbook)
                                                  |-- Pod Security "restricted", IRSA for AWS access
```

## Run it

| Command | Does | Free? |
| --- | --- | --- |
| `make p1-up` | kind cluster, observability stack, Argo CD, demo app, llama.cpp | Yes |
| `make p1-demo` | Canary a bad version and watch the analysis roll it back; run the benchmark | Yes |
| `make p1-down` | Delete everything | Yes |
| `make p1-eks-up` / `make p1-eks-down` | Same on EKS with Terraform (budget alarm first) | Paid |

## Numbers (fill from real runs)

| Measure | Value | How measured |
| --- | --- | --- |
| Time from `make p1-up` to all pods Ready | | `time make p1-up` |
| Bad canary detected and rolled back in | | Rollout events |
| SLO burn alert fired after fault injection in | | Alertmanager timestamp minus fault time |
| Model server p95 latency at N concurrent users | | `tools/python/bench.py` |
| Tokens per second (CPU, M1) | | bench output |
| EKS cost for one full run | | Cost Explorer, `CostCentre` tag |

## Failure write-up

Template: what broke, how it was detected (which alert or check), time to detect and to fix, root cause, what changed so it cannot recur. Write one from a real break you caused in `make p1-demo`.

## Built from

`terraform/eks-lab`, `gitops/github-oidc`, `gitops/github-actions`, `gitops/argocd`, `gitops/01-sync-and-rollback`, `observability/`, `observability/slo`, `observability/rollouts`, `security/pod-security`, `security/irsa`, `security/ci-image-scan`, `ai-infra/llamacpp`.
