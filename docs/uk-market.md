# UK market: what to learn, ranked by ads

> Status: the ad counts are now in `docs/ad-count-2026-12.md` (20 ads) and `docs/research/ads.md` (24 ads), with employers in `docs/employers.md`. The manual 10-ad method below is optional.

## Step 0: my counts (replace the snippet section below once done)

Status: not run. Counts below are empty until you open and save real ads.

Method:

1. Open 10 real UK ads in full (not search snippets): 5 enterprise platform roles that mention AI, 3 AI or ML platform roles (infrastructure side), 2 frontier-lab infrastructure roles.
2. Save each as `market/ads/NN.md` with front matter (`category: enterprise-ai | ai-platform | frontier`, `title`, `company`, `url`, `opened: YYYY-MM-DD`) and the ad text. `market/ads/` is git-ignored, so ad text never lands in the repo.
3. Run `make ads`. It writes `market/counts.md` with skill counts per category and how many ads ask for landing zone or guardrails together with AI.
4. Read every ad yourself as well. The script matches keywords, so check its counts against your own reading and correct by hand where it is wrong. Note corrections below.
5. Paste the table here. Then answer the question below and cut any GOAL step that no ad asks for.

### Counts

Paste `market/counts.md` here.

### Is "landing zone plus AI" really asked for?

Answer in one line with the number from the counts: X of 10 ads.

### Steps cut or kept

| Step | Ads asking for it | Keep or cut |
| --- | --- | --- |
| 9 GPU on cloud | | |
| 11 Python tooling | | |
| 11 Go operator | | |

---

## Earlier snippet research (snippet only, superseded by step 0)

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

## Step 0, first pass (2026-12-01): ads that fit "cloud foundation plus AI"

Source: search snippets only. No full ad opened yet. Counts below are NOT final.

| Role (company) | Where | What the snippet says | Fits my edge |
| --- | --- | --- | --- |
| Cloud Platform Engineering Lead (Schroders) | UK | Build, operate and secure an AI-first AWS cloud platform in a regulated enterprise | Strong |
| Senior Cloud Platform Engineer (i.AI) | UK gov | Cloud platform for AI products in public services, secure and reliable | Strong |
| AI Cloud DevOps and Platform Engineer (Capgemini) | London | Deploy and run AI and GenAI on AWS and Azure | Good |
| Senior Platform Engineer (Capsa AI) | UK | Kubernetes, GitOps, Terraform, ArgoCD, Helm, Istio, guardrails, GPU/ML workloads | Good |
| Lead Cloud Platform Engineer (a bank) | UK | Platform for digital, data and emerging AI | Good |
| Senior Cloud and AI Platform Engineer (CreateFuture) | UK | Cloud engineering standards, AI platform | Good |
| Cloud Platform Engineer (BAE Systems) | Leeds | AWS infrastructure as code with Terraform or CloudFormation | Partial |
| Cloud Foundations Engineer (EITACIES) | Location not shown | Landing zones, account provisioning, SCPs, Terraform modules | Exact skills, location unknown |
| Principal Engineer, Cloud Platform (GuideWell) | Likely US | Landing zones, account vending, guardrails | Exact skills, probably not UK |

First read:
- Enterprise ads that ask for an AI-ready cloud platform exist (Schroders, i.AI, a bank).
- Landing zone and SCP skills are named in "cloud foundations" ads. The two I found may not be UK.
- Kubernetes, Terraform, GitOps and observability repeat in almost every ad.

Still to do: open each ad in full, confirm location and pay, reach 10 UK ads, then count.
