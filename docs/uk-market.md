# UK market: what to learn, ranked by pay

Source: web search snippets, 2026-12-01. I did not open full job ads.
Salary figures come from recruiter and calculator sites. Treat them as rough.

## What the search showed

| Role | Rough UK pay | Source type |
| --- | --- | --- |
| Platform Engineer | 55k-90k | calculator site |
| SRE | 55k-100k | calculator site |
| Lead DevOps / Platform | 80k-110k | calculator site |
| MLOps (London, median) | 75k-85k | salary guide |
| MLE / MLOps with GPU Kubernetes | 100k-150k | one Indeed ad |
| Any permanent role citing Terraform | median 75k | Primis |

Skill premiums claimed by one calculator site: Kubernetes +5-15k, DevSecOps +5-10k, Terraform +4-8k, GitOps/ArgoCD +3-6k, observability +3-6k.

## What job ads asked for (the repeat pattern)

1. Cloud: AWS, Azure or GCP.
2. Infrastructure as code: Terraform (OpenTofu, Pulumi, Terragrunt also named).
3. Kubernetes in production, with monitoring and on-call.
4. CI/CD and GitOps.
5. Python for automation.
6. Security controls built in.
7. Higher pay: GPU Kubernetes, model release and rollback, observability.

## Learning order (most paid first)

| Priority | Skill | Why |
| --- | --- | --- |
| 1 | CKA | Proves Kubernetes in production |
| 2 | Terraform on AWS or Azure | Named in most ads |
| 3 | GitOps with ArgoCD or Flux | Named in most platform ads |
| 4 | Observability: Prometheus, Grafana | On-call and reliability roles |
| 5 | Python automation | Named in most ads |
| 6 | CKS, DevSecOps | Pay premium, banks and regulated firms |
| 7 | LLM serving on GPU Kubernetes | Top of the pay range, fewer jobs |

LLM infra comes last on purpose. It pays the most, but it sits on top of items 1-5. Without them you will not pass those interviews.

## Next check

Open 10 real UK ads (banks, insurers, large retail, fintech) and count skill mentions. Replace this table with your own counts.
