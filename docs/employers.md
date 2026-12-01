# Real employers and what their ads asked for

Source: ads opened on 2026-12-01 (`docs/ad-count-2026-12.md`, 20 ads; `docs/research/ads.md`, 24 ads). About 41 distinct ads, because three appear in both counts (Anthropic Cluster Infrastructure, Together AI Infra Agent Systems UK, OpenAI Platform Systems). Small, hand-picked samples, not the market. Many ads were closed or removed by the time they were read, so treat them as wording samples, not open roles. Pay appears only where the ad printed it. Nothing here comes from any employer I work for.

## Track E: enterprise and regulated finance (the fastest door)

| Employer | Role seen | What the ad leaned on | Pay in ad |
| --- | --- | --- | --- |
| Lloyds Banking Group | Lead Google Cloud Platform Engineer | General cloud platform, AI only as "emerging" | £92.7k-109.1k |
| Curve (joining Lloyds) | Data and ML Platform Lead (snippet only) | Regulated ML in production, audit trails, control evidence | £107.3k-126.2k |
| Barclays | AI Platform Engineer (snippet only, page 404 when opened) | AI gateway, inference routing, guardrails, EKS, Bedrock, IAM | not stated |
| Goldman Sachs | Senior Platform Engineer AI, VP (closed) | Cloud platform for AI | not stated |
| LSEG | Principal Engineer Kubernetes; Senior DevOps; Lead SRE (Nottingham) | Kubernetes, Terraform, multi-cloud, security. The Kubernetes ad says CKA/CKAD/CKS "preferably" and mentions secure landing zones as a team deliverable | not stated |
| Morgan Stanley | Lead Infrastructure Engineer (Python) | Python, Linux, networking, algorithmic trading infrastructure | not stated |
| State Street | Infrastructure Automation Engineer, AVP | Mostly a Splunk reporting role despite the title | not stated |
| Wise | Senior Eng Team Lead, GenAI Platform; Staff Platform ML Engineer | Python, ML platform, applied ML | £135k-175k and £145k-182k, plus RSUs |
| Ki Insurance | Senior MLOps Engineer | MLOps, light on cloud detail | not stated |
| Capgemini | Senior Azure DevOps MLOps Engineer | Azure, DevOps, MLOps | not stated |

What this track asks for most: Python, Kubernetes, Terraform, CI/CD, observability, governance and audit evidence. This is where the Cloud Foundation background counts most and where a first move is most reachable. Pay seen: about £93k-182k base, top end at fintech with equity.

## Track N: neoclouds and AI companies (best first step into GPU and inference)

| Employer | Role seen | What the ad leaned on | Pay in ad |
| --- | --- | --- | --- |
| Together AI | AI Infrastructure Systems Engineer; Infra Agent Systems UK | Kubernetes, Terraform, Go, Rust, Python, ArgoCD, distributed systems, system design | not stated |
| Nscale | AI Reliability Engineering Manager (people-manager role) | GPU fleet operations, reliability | not stated |
| Wayve | Platform Engineer, AI Enablement; Cloud Infrastructure (junior to mid, 2 to 5 years) | LLM gateway, Azure, Terraform, networking | not stated |
| Isomorphic Labs | ML Infrastructure; Inference Platform; Platform and Infrastructure | GCP-first, Python, Kubernetes, Terraform, inference, GPU scheduling | not stated |
| Faculty | Platform Engineer (March 2026 posting, may be stale) | Terraform, cloud, Python, Go, security | not stated |
| Microsoft AI | Compute Orchestration and Scheduling; AI Reliability Engineer, HPC | Scheduling, HPC, reliability | £93.5k-161.8k base (IC5, UK) |

What this track asks for most: Kubernetes, Terraform, Python, Go, distributed systems, observability, with GPU in a minority of ads. Judgement (not sourced): reachable within about 12 months with the right coding and Kubernetes depth.

## Track T: trading firms and hedge funds (pay unknown, treat as a hypothesis)

| Employer | Role seen | What the ad leaned on | Pay in ad |
| --- | --- | --- | --- |
| G-Research | Kubernetes Platform Engineer; ML Workflow Engineer; ML Engineer | Kubernetes, Python, HPC (ML Engineer is loosely infra) | not stated |
| XTX Markets | Systems Engineer, Research Technology | Linux, systems, research compute | not stated |
| QRT | Software Engineer, Research Platforms | Platform, Python | not stated |
| Man Group | Senior Platform Engineer | Kubernetes, Terraform, Python, Linux, bare metal, Ansible | not stated |
| DRW | Cloud Performance Engineer | Kubernetes, Terraform, AWS, Python, Linux, networking, low-latency tuning | not stated |
| Jump Trading | HPC Systems Engineer | Python, Go, Linux, bare metal, Slurm, Ansible | not stated |
| Squarepoint | Platform Compute Specialist | Terraform, multi-cloud, Python, Go, Rust, Linux, Prometheus | USD 120k minimum, New York only |
| Tower Research | Systems Engineer | AWS, Python, Linux, networking, Ansible | not stated |
| Jane Street | Production Engineer | OCaml, support rotation, no infra tools named | not stated |

What this track asks for most: Python, Linux internals, networking depth, Ansible, Kubernetes, bare metal and HPC. Linux was required in 5 of 6 trading ads, so it is the main differentiator. No London trading-firm infrastructure pay was found. Total-pay figures online are self-reported with tiny samples. Do not plan on a number until an ad or a recruiter gives one. G-Research Kubernetes Platform Engineer is the closest fit to current skills.

## Track L: frontier labs and big tech (the 18 to 36 month target)

| Employer | Role seen | What the ad leaned on | Pay in ad |
| --- | --- | --- | --- |
| Anthropic | Staff Infrastructure Engineer, Cluster Infrastructure; Staff SWE, Infrastructure (Distributed Systems) | Kubernetes internals at fleet scale, distributed systems, strong coding | £325k-485k and £325k-390k base |
| OpenAI | Cloud Infrastructure; Platform Systems; ChatGPT Infrastructure | Kubernetes cluster lifecycle, distributed systems, failure detection for training jobs | not stated |
| Microsoft AI | See Track N | | £93.5k-161.8k base |

These are software engineering roles at Staff level. The step up is coding and system design, not another certificate. Levels.fyi totals are equity-heavy and self-reported, so they are not planning cash.

## Use

- Pick 3 employers per track for the monthly scan: open their live ads, update this table, note changes.
- Applications are logged in `docs/applications.md`, one row each, with the ad's top 5 skills.
- Recount the skills each quarter (`docs/roadmap.md`, dynamic shift).
