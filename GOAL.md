# GOAL: Market ready in 12 weeks

## One line

Become hireable as a UK Senior Cloud Platform Engineer for AI workloads, building on my Cloud Foundation strengths with Kubernetes, model serving and AI platform operations. Learn from working solutions, and focus on the skills real UK job ads ask for most.

## Market ready when

1. CKA passed.
2. I have served an open-weights model with llama.cpp (on the laptop) and vLLM (on one short cloud GPU run), behind an OpenAI-compatible API.
3. I can explain quantisation, KV cache, batching, context length and memory sizing in plain words.
4. I have measured, with one named load tool and the same prompt set for every run: time to first token (TTFT), p50 and p95 latency, tokens per second, memory, and cost per million tokens (from the GPU run).
5. I can run and explain three portfolio projects, in 2 minutes and in 10 minutes.
6. I can draw and defend each project's architecture from memory.
7. I can fix 20 timed Kubernetes incidents, each in under 6 minutes.
8. I can answer 30 interview questions without notes, including serving questions (KV cache, batching, memory sizing, GPU choice).
9. I meet at least 80% of the required skills in each of 10 real UK ads.
10. CV and LinkedIn are positioned as "enterprise cloud foundation plus Kubernetes plus model serving plus AI platform".

The CKS follows after applications begin.

## Focus (the 20%)

| Skill | Proof |
| --- | --- |
| Kubernetes operations, CKA | 20 scenarios, exam |
| Terraform for EKS | Project 1 |
| ArgoCD, canary and rollback | Project 1 |
| Prometheus and Grafana | Project 1 |
| Kubernetes security basics: RBAC, NetworkPolicy, Pod Security | Projects 1 and 3 |
| Model serving: llama.cpp, vLLM | Project 1, serving benchmark |
| Serving performance and capacity concepts | Benchmark write-up, interview answers |
| AI landing-zone guardrails | Project 2 |

**Ad check (week 0):** llama.cpp and vLLM stay in the plan only if each one appears in at least 2 of the 10 counted ads. If one misses, drop it and use the one that passes, or a named alternative that does.

**Deferred:** Go and operators, KubeRay, distributed GPU training, deep service mesh, CUDA and kernel work, training and fine-tuning, ML theory, prompt engineering, and anything in fewer than 2 of the 10 ads.

## Learning method (every lesson)

1. **Run** a working solution.
2. **Inspect** every field and command.
3. **Explain** it in plain language. If I cannot, I open the official docs. No guessing.
4. **Break** it on purpose and read the failure.
5. **Rebuild** it from memory, under a real stopwatch.
6. **Tie it back** to Cloud Foundation work.

Rules:
- Mark every command "run" or "not run".
- Verify facts against official sources I opened. Anything else is "not checked".
- Write tests before the script.
- Public or invented examples only. No L&G material and no secrets.
- No real cloud spend without an explicit decision. A budget alarm goes in before any cloud build. Destroy resources after each run.

## Portfolio

| Project | What it is |
| --- | --- |
| 1. AI-ready EKS platform | Terraform EKS, ArgoCD, Prometheus and Grafana, a model served from a weights volume, autoscaling, canary and rollback, NetworkPolicy, Pod Security, budget alarm |
| 2. AI landing-zone guardrails | Terraform SCPs for AI (regions, approved models, logging, GPU cost tags, VPC only), Bedrock invocation logging, VPC endpoints. Tested with `terraform test`, applied in a sandbox, each deny proven |
| 3. Kubernetes incident playbook | 20 runnable scenarios with break, check, fix, explanation and my real timed results |

Each project has a README, an architecture diagram, one-command up and down, measured results, and a failure-and-fix write-up.

## Serving benchmark (part of Project 1)

| Run | Where | Server | Measures |
| --- | --- | --- | --- |
| A | Laptop, kind on Colima, CPU | llama.cpp server | TTFT, p50, p95, tokens per second, memory |
| B | EKS, one GPU node, short run | vLLM | Same, plus cost per million tokens |

- Same model family and prompt set for both runs. Quantisation level written down.
- One load tool for both runs, named in the README, with its exact command.
- Run B: budget alarm first, time-boxed, cluster destroyed after, cost recorded from the bill.
- Not checked yet: whether vLLM runs on the laptop's Arm Linux CPU. Run B on GPU avoids depending on it.

## 12-week sequence (about 10 hours a week)

| Week | Focus | Done when |
| --- | --- | --- |
| 0 | Laptop lab, `make verify` and `make selftest`, CNCF exam facts, 10-ad skill counts (including llama.cpp and vLLM) | Lab works, counts written in `docs/uk-market.md` |
| 1 | CKA troubleshooting scenarios 01-10 | Each under 6 minutes |
| 2 | Networking, scenarios 11-15 | Same |
| 3 | Cluster admin: kubeadm upgrade, etcd backup and restore, RBAC, scenarios 16-20 | Restore done twice, timed |
| 4 | Workloads and storage, CKA mock 1 | Score written down |
| 5 | CKA mocks 2 and 3, sit the exam | **CKA passed** |
| 6 | EKS with Terraform, ArgoCD, canary and rollback | One canary promoted, one rolled back, cluster destroyed by code |
| 7 | Serving run A on the laptop, observability, then serving run B on one GPU node | Both benchmark tables filled, GPU cost recorded, resources destroyed |
| 8 | AI guardrails: tests, sandbox apply, deny tests | Every guardrail proven by a real AccessDenied |
| 9 | Portfolio write-ups and diagrams | Each project explained in 2 and 10 minutes |
| 10 | Interview practice, 30 questions including serving | Answered without notes |
| 11 | CV, LinkedIn, 10 applications | **Market ready** |
| 12 | Begin CKS while applying | First CKS domain done |

If behind, cut scope within the week. Do not move the CKA date.

## After market ready

1. Finish the CKS.
2. Add Python or Go only if the ads justify them.
3. Larger GPU serving work (multi-GPU, autoscaling on queue depth) only if the ads ask for it.

## Tracking

Progress in `docs/tracker.md`. Review every Sunday: what was run, what was only read, am I on track for the CKA date, what gets cut next week.
