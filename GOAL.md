# GOAL: Market ready in 12 weeks

## One line

Be hireable as a Senior Cloud Platform Engineer for AI workloads in the UK. My Cloud Foundation work is the base. Kubernetes and the AI platform go on top. I learn only from working solutions, and I learn only the 20% that UK job ads ask for most.

## What "market ready" means (the finish line)

I am market ready when all of these are true:

1. CKA passed.
2. I can serve an open-weights model behind an OpenAI-compatible API with two engines (llama.cpp on CPU, vLLM), explain the trade-offs (model size vs memory, quantisation, KV cache, continuous batching, context length), and show a benchmark table: time to first token, p50/p95 latency, tokens per second, memory, cost per million tokens.
3. Three portfolio projects run from one command, and I can explain each one in 2 minutes and in 10 minutes.
4. I can draw each project's architecture from memory and defend every choice.
5. I can fix 20 broken-cluster scenarios, each in under 6 minutes.
6. I can answer 30 scenario-style interview questions out loud, without notes.
7. 10 real UK ads checked: I meet at least 80% of the required skills in each.
8. CV and LinkedIn rewritten around one line: "enterprise cloud foundation plus Kubernetes plus model serving plus AI platform".

The CKS comes after this line. It adds a pay premium, but it is not needed to start applying.

## The 80/20: what I learn, and what I cut

Learn (the 20% that shows up in most ads):

| Skill | Why | Proof |
| --- | --- | --- |
| Kubernetes operations | In almost every platform ad | CKA plus 20 scenarios |
| Terraform for EKS | Most named IaC tool, and I already know it | Project 1 |
| GitOps with ArgoCD | Named in most platform ads | Project 1 |
| Prometheus and Grafana | On-call and reliability | Project 1 |
| Kubernetes security basics: RBAC, NetworkPolicy, Pod Security | Regulated firms ask first | Projects 1 and 3 |
| Model serving engines: llama.cpp server, vLLM, OpenAI-compatible API | AI platform ads name vLLM and inference serving | Serving lab, Project 1 |
| Serving concepts: quantisation, KV cache, batching, context length, memory sizing | They decide node size, GPU choice and cost | Serving lab benchmark |
| Serving on Kubernetes: weights on a volume, readiness on model load, autoscale on concurrency, canary between model versions | The "AI platform" part of the role | Project 1 |
| AI guardrails in a landing zone | My edge. Few AI engineers have it | Project 2 |

Cut for now (low return, or not asked for in the ads):

- Go and writing operators.
- KubeRay, Kueue, multi-node GPU training.
- Service mesh deep dives.
- Model training, fine-tuning, ML theory, prompt engineering, model quality evaluation.
- Inference kernels and CUDA. KServe beyond reading one working example.
- Any tool that appears in fewer than 2 of my 10 counted ads.

## How I learn (the only method)

Every lesson follows the same six steps. No step is skipped.

1. **Run it.** Start from a solution that works. Run it and watch it work.
2. **Read it.** Go through every line: each YAML field, each flag, each resource.
3. **Explain it.** Write in plain words what each part does and why it is there. If I cannot explain a line, I look it up in the official docs. I do not guess.
4. **Break it.** Change one thing on purpose. Watch how it fails. Read the error.
5. **Rebuild it.** Fix it from memory, timed. Then rebuild the whole thing from a blank file.
6. **Tie it back.** One line: where would this show up in my Cloud Foundation work?

Rules that keep it honest:

- No guessing. A fact comes from a run I did or an official doc I opened. Anything else is marked "not checked".
- Every command in the repo is marked "run" or "not run".
- Times are real stopwatch times.
- Scripts get tests first.
- Nothing from L&G systems, accounts or internal docs goes in this repo.

## The three portfolio projects (these are my interview stories)

| Project | What it is | Shows |
| --- | --- | --- |
| 1. AI-ready EKS platform | Terraform builds EKS. ArgoCD deploys apps. Prometheus watches. A small model is served by vLLM or llama.cpp from a weights volume, behind a Service, autoscaled on concurrency, with a canary to a second model version and rollback, serving metrics in Prometheus, NetworkPolicy, Pod Security and a budget alarm | I can run a platform that AI teams use |
| 2. AI landing zone guardrails | Terraform: SCPs for AI (regions, approved models, logging, GPU cost tags, VPC only), Bedrock invocation logging, VPC endpoints. Tested with `terraform test`, applied in a sandbox | I can make AI safe to adopt in a regulated firm |
| 3. Kubernetes incident playbook | 20 runnable broken-cluster scenarios. Each has break, check, fix, explanation and my timed result | I can be on call for Kubernetes |

Each project needs: a README with an architecture diagram, one-command up and down, measured numbers, and a "what broke and how I fixed it" section.

## Plan (12 weeks, about 10 hours a week)

| Week | Focus | Done when |
| --- | --- | --- |
| 0 | Set up the Mac. `make lab-up`, `make verify`, `make selftest`. Check exam facts on the CNCF pages. Count skills in 10 UK ads | Lab works. Ad counts written in `docs/uk-market.md` |
| 1 | Troubleshooting scenarios 01-10, using the six-step method | Each fixed in under 6 minutes |
| 2 | Networking: Services, DNS, Ingress, NetworkPolicy. Scenarios 11-15 | Same |
| 3 | Cluster admin: kubeadm upgrade, etcd backup and restore, RBAC. Scenarios 16-20 | Restore done twice, timed |
| 4 | Workloads, scheduling, storage. CKA mock 1 | Mock score written down |
| 5 | CKA mocks 2 and 3. Book and sit the CKA | **CKA passed** |
| 6 | Project 1, part 1: Terraform EKS in a sandbox, budget first, ArgoCD | App deployed from Git, cluster destroyed by code |
| 7 | Model serving lab, local on kind: llama.cpp and vLLM CPU, same prompts, 2 quantisations, load test. Then Project 1, part 2: serve on EKS, Prometheus, Grafana, alert, HPA, canary, NetworkPolicy, Pod Security | Benchmark table filled from real runs. One alert fires and is fixed. Canary rolled back once |
| 8 | Project 2: guardrails module, tests, sandbox apply, deny tests | Every guardrail proven by a real AccessDenied |
| 9 | Project 3 write-up. All three READMEs and diagrams | Each project explained out loud in 2 and 10 minutes |
| 10 | Interview prep: 30 questions, architecture drawings, mock interview | Answered without notes |
| 11 | CV, LinkedIn, 10 applications matched to the ad counts | **Market ready** |
| 12 | Start the CKS while applying | First CKS domain done |

If a week slips, cut scope inside the week. Do not move the CKA date.

## After market ready (phase 2)

1. CKS, all six domains, using the same six-step method.
2. GPU node pool on EKS: taints, device plugin, vLLM on one GPU, same benchmark as the serving lab, cost per hour and per million tokens. Run once, measure, destroy.
3. Only if the ads ask for them: Python platform tooling, Go operator.

## Not in scope

- Becoming an ML, LLM or AI researcher.
- Spending real money without my explicit decision. Budget alarm before any cloud build.
- Learning anything no ad asks for.

## Weekly check (Sunday, 15 minutes)

1. What did I run, and what did I only read?
2. Which scenarios can I fix from memory, and how fast?
3. Am I on track for the CKA date?
4. What gets cut next week to stay on track?

Tracked in `docs/tracker.md`.
