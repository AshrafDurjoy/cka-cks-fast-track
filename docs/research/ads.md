# UK infrastructure job ads: skills sample (24 ads)

Date seen: 2026-12-01. Public information only. This is a small, hand-picked, unrepresentative sample. Read the caveats section before drawing conclusions.

## Method

- Target was 24 ads in four groups of 6. I reached 24, but group A is weak (see caveats).
- Ads were read from the employers' public applicant-tracking endpoints (Greenhouse, Ashby and Workday public JSON), which return the same ad text as the public ad page. One Goldman Sachs ad was opened with a normal page fetch on a job-board mirror. LinkedIn (HTTP 429), efinancialcareers (HTTP 405) and the Goldman careers page (JavaScript shell, empty) could not be opened.
- Coding: R = in the required/essential/qualifications list or in the core responsibilities; N = under preferred/nice to have/plus/advantageous; - = not mentioned. Coding is my judgement from reading the text, not a keyword count. Where an ad lists alternatives ("Go, Python or Rust"), each named alternative is marked R, which overstates any single one.
- Some ads were only partly read. For Jane Street, Man Group (tail), Jump (nice-to-have tail), the three OpenAI ads and the Anthropic ads I read the requirements section or keyword-bearing lines, not every sentence.
- Selection: I scanned the public job feeds of about 60 employers for London infrastructure/platform/SRE titles and picked ads that fit each group, with a bias to ones that were easy to read in full. This is not random.

## The 24 ads

Salary is stated only where the ad itself stated it. Most UK ads do not state salary.

### Group A: enterprise / regulated

| ID | Employer | Title | URL | Salary | Notes |
|---|---|---|---|---|---|
| A1 | Goldman Sachs | Cloud Engineering & Architecture, Senior Platform Engineer AI, VP | https://jobs.anitab.org/companies/goldman-sachs/jobs/87241865-cloud-engineering-architecture-senior-platform-engineer-ai-vice-president | not stated | London, posted 2026-07-23, marked "no longer accepting applications" at fetch time. Still a valid sample of current wording. |
| A2 | LSEG | Senior DevOps Engineer (SwapClear) | https://lseg.wd3.myworkdayjobs.com/Careers/job/London-United-Kingdom/Senior-DevOps-Engineer_R0121137 | not stated | London, start date 2026-07-27 |
| A3 | LSEG | Lead SRE, Architecture & Reliability | https://lseg.wd3.myworkdayjobs.com/Careers/job/GBR-Nottingham-1-Chapel-Qtr/Lead-Site-Reliability-Engineer_R0118571 | not stated | Nottingham, not London. 2026-11-16 |
| A4 | LSEG | Principal Engineer, Kubernetes | https://lseg.wd3.myworkdayjobs.com/Careers/job/London-United-Kingdom/Principal-Engineer---Kubernetes_R0122298 | not stated | London, 2026-09-04 |
| A5 | Morgan Stanley | Lead Infrastructure Engineer (Python) | https://ms.wd5.myworkdayjobs.com/External/job/London-United-Kingdom/Lead-Infrastructure-Engineer_PT-JR039053 | not stated | London, algorithmic trading infrastructure. 2026-11-25 |
| A6 | State Street | Infrastructure Automation Engineer, AVP | https://statestreet.wd1.myworkdayjobs.com/Global/job/London-England/Infrastructure-Automation-Engineer--Assistant-Vice-President_R-801097 | not stated | London. Mostly a Splunk reporting/data-quality role despite the title. 2026-11-13 |

### Group B: AI / ML platform and inference infrastructure

| ID | Employer | Title | URL | Salary | Notes |
|---|---|---|---|---|---|
| B1 | Isomorphic Labs | Principal Software Engineer (ML Infrastructure) | https://job-boards.greenhouse.io/isomorphiclabs/jobs/5818858004 | not stated | London, 2026-11-06 |
| B2 | Isomorphic Labs | Staff Software Engineer (Inference Platform) | https://job-boards.greenhouse.io/isomorphiclabs/jobs/5837899004 | not stated | London, 2026-09-23 |
| B3 | Isomorphic Labs | Senior Software Engineer (Platform & Infrastructure) | https://job-boards.greenhouse.io/isomorphiclabs/jobs/5539669004 | not stated | London, 2026-11-16 |
| B4 | Together AI | Senior Software Engineer, Infra Agent Systems UK | https://job-boards.greenhouse.io/togetherai/jobs/5222270007 | not stated | London, 2026-11-03 |
| B5 | Wayve | Platform Engineer, Cloud Infrastructure | https://jobs.ashbyhq.com/wayve/c00ffab0-fa2d-4faf-9678-14d24f75e549 | not stated | London, 2026-10-05. Junior-to-mid (2 to 5 years), mainly Azure. Weak fit for "senior" but kept as a data point. |
| B6 | Faculty | Platform Engineer | https://jobs.ashbyhq.com/faculty/ffb24889-b115-4f6e-8d69-cc385b95dac7 | not stated | London, 2026-03-09 (older posting) |

### Group C: trading firm / hedge fund / HFT

| ID | Employer | Title | URL | Salary | Notes |
|---|---|---|---|---|---|
| C1 | Jane Street | Production Engineer | https://www.janestreet.com/join-jane-street/apply/5168486002?gh_jid=5168486002 | not stated | London, 2026-11-25. Ad names no infrastructure tools at all, only OCaml and a support rotation. |
| C2 | DRW | Cloud Performance Engineer | https://job-boards.greenhouse.io/drweng/jobs/8126077 | not stated | London, 2026-11-23 |
| C3 | Jump Trading | HPC Systems Engineer | https://www.jumptrading.com/hr/job?gh_jid=7405156 | not stated | London, 2026-11-20 |
| C4 | Man Group | Senior Platform Engineer | https://job-boards.eu.greenhouse.io/mangroup/jobs/4838225101 | not stated | London, 2026-10-28 |
| C5 | Squarepoint Capital | Platform Compute Specialist | https://www.squarepoint-capital.com/open-opportunities?id=6119781&gh_jid=6119781 | USD 120,000 minimum, New York only (not a UK figure) | Multi-location incl. London, 2026-10-28 |
| C6 | Tower Research Capital | Systems Engineer | https://www.tower-research.com/open-positions/?gh_jid=7992696 | not stated | London, 2026-11-27 |

### Group D: frontier lab / big tech London infrastructure

No big-tech ad (Google, Meta, Microsoft, AWS) made it into this group. All six are frontier labs, so "D" here means frontier-lab only.

| ID | Employer | Title | URL | Salary | Notes |
|---|---|---|---|---|---|
| D1 | Anthropic | Staff Infrastructure Engineer, Cluster Infrastructure | https://job-boards.greenhouse.io/anthropic/jobs/5211297008 | GBP 325,000 to 485,000 | London, 2026-11-30 |
| D2 | Anthropic | Staff Software Engineer, Infrastructure (Distributed Systems) | https://job-boards.greenhouse.io/anthropic/jobs/5387083008 | GBP 325,000 to 390,000 | London, 2026-11-30 |
| D3 | Anthropic | Staff+ Software Engineer, Platform Connectivity | https://job-boards.greenhouse.io/anthropic/jobs/5394948008 | USD 405,000 to 485,000 shown (London or SF; London figure not separately captured) | Product-backend flavoured, names no infra tools |
| D4 | OpenAI | Software Engineer, Cloud Infrastructure | https://jobs.ashbyhq.com/openai/29c2c171-fb63-4985-9ac5-229b2ff5ced6 | not stated | London. Ashby shows published 2025-10-01, so possibly a long-open requisition |
| D5 | OpenAI | Software Engineer, Platform Systems | https://jobs.ashbyhq.com/openai/4349f80b-3518-4e4d-b9eb-3e5e9b490cc7 | not stated | London, 2026-01-23. Failure detection/profiling for large AI training jobs |
| D6 | OpenAI | Software Engineer, ChatGPT Infrastructure | https://jobs.ashbyhq.com/openai/621bb104-9daa-4c9e-949a-03d5730334e8 | GBP 194,000 to 280,000 | London, 2026-07-28 |

## Skills matrix (ads x skills)

R = required/essential/core responsibility, N = nice-to-have, - = not mentioned.

Column key: K8s Kubernetes; CK CKA/CKS mention; TF Terraform; AWS; GCP; Az Azure; GitOps ArgoCD/Flux; PG Prometheus/Grafana; Py Python; Go; C++; Rs Rust; Lx Linux internals/kernel tuning; Net networking depth; BM bare metal/OpenStack/VMware/HPC hardware; Ans Ansible/Puppet/Salt; LZ landing zone/multi-account governance; Sec security/compliance/regulation; GPU GPU/CUDA; Inf vLLM or inference serving; Sch Ray/Kueue/Slurm/schedulers; MLO MLOps tools or ML platform work; SM service mesh; SD system design or design interview mentioned; AIW platform for AI/ML workloads is the job; AIO AI used by the engineer or for ops (AI-assisted engineering, AIOps, agents).

```
id,K8s,CK,TF,AWS,GCP,Az,GitOps,PG,Py,Go,C++,Rs,Lx,Net,BM,Ans,LZ,Sec,GPU,Inf,Sch,MLO,SM,SD,AIW,AIO
A1,R,-,R,R,-,-,-,N,-,-,-,-,-,R,-,-,-,R,-,-,-,-,-,-,-,R
A2,R,-,R,R,-,R,-,-,N,-,-,-,-,-,-,R,-,R,-,-,-,-,-,-,-,R
A3,N,-,N,R,-,-,-,-,R,R,-,-,-,-,-,-,-,N,-,-,-,-,-,-,-,R
A4,R,N,R,R,R,R,-,-,-,-,-,-,-,R,-,-,R,R,-,-,-,-,-,-,-,-
A5,-,-,-,-,-,-,-,-,R,-,-,-,R,R,-,-,-,-,-,-,-,-,-,-,-,N
A6,-,-,-,-,-,-,-,-,R,-,-,-,-,-,-,-,-,R,-,-,-,-,-,-,-,-
B1,N,-,-,-,N,-,-,-,R,-,-,-,-,-,-,-,-,-,-,N,-,N,-,-,R,-
B2,R,-,-,-,R,-,-,-,-,-,-,-,-,-,-,-,-,-,R,R,N,R,-,-,R,-
B3,R,-,R,-,N,-,-,R,R,-,-,-,-,-,-,-,-,N,-,-,-,N,-,-,N,-
B4,R,-,R,-,-,-,R,N,R,R,-,R,-,-,N,-,-,-,N,-,-,-,-,R,N,R
B5,N,-,R,R,R,R,-,-,-,-,-,-,-,R,-,R,-,-,-,-,-,-,-,R,-,-
B6,N,-,R,R,R,R,-,-,R,R,-,-,-,-,-,-,-,R,-,-,-,R,-,-,R,-
C1,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-
C2,R,-,R,R,N,-,-,-,R,N,N,-,R,R,-,-,-,R,-,-,-,-,-,-,-,-
C3,-,-,-,-,-,-,-,-,R,R,-,-,R,N,R,R,-,-,-,-,R,-,-,-,-,-
C4,R,-,R,-,-,-,N,-,R,-,-,-,R,-,R,R,-,-,-,-,-,-,-,-,-,-
C5,N,-,R,R,R,R,N,R,R,R,-,R,R,N,N,R,-,R,-,-,-,-,-,-,-,-
C6,N,-,-,R,-,-,-,-,R,-,-,-,R,R,-,R,-,-,-,-,-,-,-,-,-,-
D1,R,-,R,R,R,R,N,-,R,R,-,R,-,N,-,-,-,N,-,-,-,-,N,-,-,-
D2,R,-,R,R,R,-,-,-,R,R,-,R,N,-,-,-,-,N,N,-,-,N,-,-,-,-
D3,-,-,-,-,-,-,-,-,N,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,-,R
D4,R,-,R,R,-,R,-,-,-,-,-,-,-,-,-,-,-,R,-,-,-,-,-,-,-,-
D5,-,-,-,-,-,-,-,-,-,-,-,-,-,R,-,-,-,-,-,-,-,-,-,-,R,-
D6,-,-,-,-,-,-,-,-,-,-,-,-,-,N,-,-,-,-,-,-,-,-,-,-,-,-
```

Coding notes and known weak points:
- A1 Goldman: LZ left as "-" because the ad says "enable use of public cloud safely and securely" and "reference architectures" but never says landing zone, accounts or SCPs. It is the closest to your background in A.
- A4 LSEG Principal Kubernetes: the only ad in the sample that uses the words "secure landing zones" (as something the managed team builds). CKA/CKAD/CKS is "preferably".
- B5 Wayve and B6 Faculty: K8s marked N because the ad only says "containerised workloads and orchestration platforms" without naming Kubernetes.
- D5 and D6 OpenAI: the ad bodies name almost no tools. Absence of "-" cells here means "not stated", not "not used".
- D4 OpenAI Cloud Infrastructure explicitly says the focus is "shared CPU compute foundation ... rather than specialized GPU optimization".
- C1 Jane Street: all "-" because the ad lists only generic traits. Interview content exists but is not in the ad.
- SD is only marked where the ad text mentions system design as a skill (Together AI) or the interview stages (Wayve: programming, system design and a domain interview). Other employers certainly test this but do not say so in the ad.

## Counts per group

Counts are R / N out of 6 ads. Only skills mentioned at least once in the group are shown.

Group A (enterprise/regulated):
K8s 3/1, CK 0/1, TF 3/1, AWS 4/0, GCP 1/0, Az 2/0, PG 0/1, Py 3/1, Go 1/0, Lx 1/0, Net 3/0, Ans 1/0, LZ 1/0, Sec 4/1, AIO 3/1 (+1 N). AI-workload hosting (AIW), GPU, inference, MLOps: 0.

Group B (AI/ML platform):
K8s 3/3, TF 4/0, AWS 2/0, GCP 3/2, Az 2/0, GitOps 1/0, PG 1/1, Py 4/0, Go 2/0, Rs 1/0, Net 1/0, BM 0/1, Ans 1/0, Sec 1/1, GPU 1/1, Inf 1/1, Sch 0/1, MLO 2/2, SD 2/0, AIW 3/2, AIO 1/0.

Group C (trading/HFT/hedge fund):
K8s 2/2, TF 3/0, AWS 3/0, GCP 1/1, Az 1/0, GitOps 0/2, PG 1/0, Py 5/0, Go 2/1, C++ 0/1, Rs 1/0, Lx 5/0, Net 2/2, BM 2/1, Ans 4/0, Sec 2/0, Sch 1/0. GPU, inference, MLOps, landing zone: 0.

Group D (frontier labs):
K8s 3/0, TF 3/0, AWS 3/0, GCP 2/0, Az 2/0, GitOps 0/1, Py 2/1, Go 2/0, Rs 2/0, Lx 0/1, Net 1/2, Sec 1/2, GPU 0/1, MLO 0/1, SM 0/1, AIW 1/0, AIO 1/0.

Whole sample (24): TF 13/1, AWS 12/0, Py 14/2, K8s 11/6, Sec 8/4, GCP 7/3, Az 7/0, Go 7/1, Net 7/4, Lx 6/1, Ans 6/0, Rs 4/0, GitOps 1/3, PG 2/2, GPU 1/2, Inf 1/1, Sch 1/1, MLO 2/3, LZ 1/0, CK 0/1, C++ 0/1, SM 0/1, SD 2/0.

Skills seen 3+ times that were not on your list (rough hand tally from the same 24 ads): Docker/containers (about 10), CI/CD named explicitly (about 8), Bash/shell scripting (about 6), Helm/Kustomize (2), Splunk/Datadog (3), "AI-assisted engineering" as a working-practice requirement (6, mostly enterprise and trading ads), IAM/identity (5), on-call rota stated (5), Java (2).

## Key answers

### 1. Is "landing zone plus AI" actually asked for?

Not in this sample. 0 of 24 ads ask for both.
- Landing zone / multi-account governance appears in 1 of 24 ads (A4, LSEG Principal Kubernetes, as a team deliverable rather than a skill line).
- AI workload hosting (the platform exists to run training, inference or ML) is the job in 4 of 24 ads and a nice-to-have in 2 more, all in groups B and D. None of those ads mention landing zones, Control Tower or SCPs.
- In group A, "AI" appears in 5 of 6 ads, but as AI used by the engineer (AI-assisted engineering, AIOps, self-healing infrastructure, Bedrock as a nice-to-have), not as GPU, inference or ML platform workloads. Goldman A1 is the closest to "cloud platform plus AI" and it is about agentic self-healing and AI FinOps on AWS, not hosting models.
- Seen only in search snippets, not opened, and so not counted: a Barclays AI Platform Engineer ad whose snippet lists AWS, EKS, Bedrock, inference routing and guardrails, and an efinancialcareers SRE ad whose snippet mentions SageMaker endpoints and GPU node groups. These suggest enterprise AI-platform roles do exist, but I could not verify them.
- Honest reading: the combination exists in enterprises as "AWS platform engineer who also supports AI/Bedrock/SageMaker", not as a named "landing zone for AI" role. Your landing zone work is a plausible bridge into such roles, but this sample does not show employers asking for it by name.

### 2. Skills appearing in 4+ ads per group (R or N counted together)

Group sizes are 6, so 4+ means two thirds or more.
- A: Kubernetes (4), Terraform (4), AWS (4), Python (4), security/compliance/regulation (5), AI-assisted engineering (4 as R, 5 with N). Strict R-only: AWS (4), security (4).
- B: Kubernetes (6), Terraform (4), GCP (5), Python (4), MLOps/ML-platform work (4), AI-workload hosting (5). Strict R-only: Terraform (4), Python (4).
- C: Python (5), Linux internals/kernel (5), Ansible or similar config management (4), Kubernetes (4), networking depth (4). Strict R-only: Python (5), Linux (5), Ansible (4).
- D: none reached 4. Kubernetes, Terraform, AWS, Python and security reach 3 each. Staff-level frontier-lab ads here are short and name few tools.

### 3. What you would be missing (assuming your stack is AWS landing zones, Control Tower, SCPs, Terraform, networking, CI/CD, guardrails, cost)

Covered by your background and common in the sample: Terraform, AWS, security/compliance, CI/CD, general networking, cost. These are the most frequent skills overall.

Gaps, in rough order of how much they matter to the higher-paid groups here:
1. Hands-on Kubernetes depth beyond cluster use: required in 11 of 24 ads, nice in 6 more. Staff-level ads ask for cluster lifecycle, upgrades, CNI/eBPF, multi-cluster. CKA/CKS itself appeared in only 1 ad (LSEG, "preferably"), so certification is a weak signal here; demonstrable depth is what the ads describe.
2. A real programming language for infrastructure: Python in 14 ads, Go in 7, Rust in 4 (as one of several named options), C++ in 1 as a nice-to-have. The Anthropic and Together ads expect Go/Rust/Python-level software engineering; Jane Street and Morgan Stanley emphasise coding ability.
3. Linux internals, kernel tuning, networking stack: required in 5 of 6 trading ads (also tcpdump/strace, DPDK, kernel bypass, low-latency EC2 tuning) and a nice-to-have at Anthropic. This is the main differentiator for group C.
4. GPU, inference serving and schedulers (CUDA/NVIDIA, vLLM-style serving, Slurm, Kueue, Ray): appears only in B2 (R), D2, B4 (N), B1, C3 (Slurm R), so 5 of 24 in any form. The sample suggests it is a specialism rather than a baseline expectation, but it is exactly what separates AI platform roles from cloud platform roles.
5. Bare metal / OpenStack / VMware / HPC and Ansible-style config management: Man Group, Jump, Squarepoint, Tower. Ansible is R in 6 ads.
6. GitOps (ArgoCD/Flux) and Prometheus/Grafana: low counts (GitOps R in 1, N in 3; Prometheus/Grafana R in 2, N in 2), but named in several AI and trading ads.
7. GCP: R in 7, N in 3; common in group B (Isomorphic is GCP-first) and in Squarepoint/Anthropic. Azure R in 7.
8. Interview readiness: coding and system design are rarely written in ads (2 of 24) but are the real gate at frontier labs and trading firms. The ads do not tell you the bar; docs/research/hiring-bar.md covers that separately.

## Salary signals (very thin)

Only 3 UK ads state a figure: Anthropic Staff roles GBP 325k to 485k and GBP 325k to 390k, and OpenAI ChatGPT Infrastructure GBP 194k to 280k. Anthropic D3 shows USD 405k to 485k. The enterprise (A), AI-platform (B) and trading (C) ads in this sample state no UK salary. A search snippet (not opened) quoted GBP 95k to 130k plus bonus for a Principal Cloud Engineer (AWS landing zones) at the consultancy Cloudscaler, which is the closest thing to a landing-zone salary data point I saw. See pay.md in this folder for pay research done separately.

## Caveats (be sceptical of every number above)

- Sample size is 24, hand-picked, 6 per group. Percentages from 6 ads are close to meaningless; use them as colour, not evidence.
- Not random: I chose employers whose feeds were reachable via public APIs (Greenhouse, Ashby, Workday). Banks and insurers using other systems (Barclays, HSBC, Lloyds, NatWest, Aviva, L&G, BlackRock infra roles) are missing or under-represented. Several trading firms (HRT, Citadel, G-Research, XTX, Optiver) are absent.
- Group A is the weakest. Three of six are LSEG, one is in Nottingham (A3), one is closed (A1), and one (A6) is really a Splunk reporting role. No bank ad that I could open actually asked for AI workload hosting. The Barclays AI platform ads were only seen in snippets.
- Group D is frontier labs only, no Google, Meta, Microsoft or AWS London roles. Staff-level lab ads are written loosely, so absence of a skill does not mean it is not tested.
- Group B includes a junior-to-mid Wayve ad (B5) and a 2026-03 Faculty ad that may be stale.
- Ad text under-reports real requirements (especially at trading firms and labs, where interviews test more than the ad lists) and over-reports buzzwords (especially at enterprises).
- Coding of R vs N is my judgement; a second reader would differ on a handful of cells. Counts of extra skills (Docker, CI/CD, Bash) are rough hand tallies.
- Posting dates are from the ATS feed (updated/published/start date) and not always the true first-posted date.

## URLs: opened versus only seen in search results

Opened (text read in full or in the requirements sections):
- All 24 URLs in the tables above. Mechanism: the employer's public ATS JSON (Greenhouse, Ashby, Workday) for 23; a normal page fetch of the job-board mirror for A1 (Goldman Sachs).

Only seen in search results or listings, not opened or failed to open:
- https://www.linkedin.com/jobs/view/4476405705/ (Barclays AI Platform Engineer; fetch returned 429)
- https://jobs.sitepoint.com/barclays-bank-plc/aimlops-platform-engineer-6068637/ (Barclays AI/MLOps Platform Engineer; 404)
- https://higher.gs.com/roles/177501 (Goldman original page; opened but content did not render, so A1 was read from the mirror)
- https://www.efinancialcareers.co.uk/jobs-UK-London-Service_Reliability_Engineer.id24653940 (employer unknown; fetch returned 405)
- https://www.efinancialcareers.co.uk/jobs-UK-London-Senior_Site_Reliability_Engineer.id24492374 (GCP SRE; snippet only)
- https://www.linkedin.com/jobs/view/4371488867/ and the Glassdoor listing for the Cloudscaler Principal Cloud Engineer (AWS) (snippet only; consultancy, not in the sample)
- Other London infra titles seen in feed listings but not read, for follow-up: Anthropic Staff+ Safeguards Infrastructure; OpenAI Software Engineer, Compute Infrastructure (San Francisco, not London); Jump DevOps/High Performance Trading System Engineer (https://www.jumptrading.com/hr/job?gh_jid=6004172); Squarepoint Infrastructure Developer; Palantir Backend Software Engineer, Infrastructure (https://jobs.lever.co/palantir/2cd25c0b-088d-4a5c-9b96-1165a33fe652); Wayve Engineering Manager, Compute and Data Platform (https://jobs.ashbyhq.com/wayve/6ac4d9d0-f0e2-47a1-b0ef-712c9bde1d4d); DRW Staff Engineer, Data Platform.

## Suggested next step to firm this up

Add 10 to 15 more group A ads from banks and insurers that actually advertise AI platform roles (Barclays, HSBC, Lloyds, NatWest, Aviva, L&G, Schroders), and 6 Big Tech London SRE/infra ads, then recount. Until then, treat "landing zone plus AI is not asked for by name" as a tentative finding, not a conclusion.
