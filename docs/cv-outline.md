# CV outline (exit criterion 5)

Status: draft. Fill only with things you have actually done and can show. Every bullet links to a folder in this repo or a public artefact. No employer-confidential detail: describe scale and outcomes in general terms your employer would be fine with.

## Headline

Enterprise cloud foundation engineer, Kubernetes (CKA, CKS) and AI platform. I build the landing zone, guardrails and platform that let regulated firms run AI workloads safely.

## Summary (3 lines)

1. Years building AWS multi-account foundations: landing zones, Control Tower, account vending, SCPs, Terraform at scale, Transit Gateway and DNS, CI/CD for infrastructure.
2. Kubernetes: CKA (date), CKS (date). Runs platform workloads with GitOps, observability and security controls.
3. AI platform: serves models on Kubernetes with autoscaling, network isolation and cost controls, and writes the landing zone guardrails AI services need.

## Evidence section (link each)

| Claim | Evidence in this repo | Measured number |
| --- | --- | --- |
| Serve a model on Kubernetes from one command | `ai-infra/` | p50/p95 latency, tokens/s, scale-up time |
| Landing zone guardrails for AI | `terraform/modules/ai-guardrails/` | tests passing, sandbox run date |
| GPU cost control | `terraform/envs/gpu-lab/` | cost per hour recorded |
| GitOps | `platform/gitops/` | rollback time |
| Observability | `platform/observability/` | alert fire-to-fix time |

## Keywords

Take them from `market/counts.md`, top 15 by total. Use the ad's own words.
