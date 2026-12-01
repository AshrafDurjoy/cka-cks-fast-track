# Internet sweep log

Status: one row per build-loop cycle. Each cycle searches a different angle, so the course keeps up with what employers and projects are doing. Findings are snippets unless the page was opened; nothing here is copied into lessons without a source line.

Angles to rotate through: job ads (labs, neoclouds, trading, banks), CNCF and Kubernetes release notes, GPU and inference projects (vLLM, SGLang, KServe, LWS, Dynamo), schedulers (Kueue, Volcano, Slurm, Ray), observability and SRE practice, security and supply chain, platform engineering, interview reports, conference talks (KubeCon, SREcon), cost and FinOps.

| Date | Cycle | Angle | Query | Finding (one line) | Source (opened or snippet) | Action |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-01 | 0 | Job ads | AI infrastructure engineer London 2026 | GPU bin-packing, LLM routing and budgets, bare-metal Kubernetes, one platform API over many backends | snippets: Together AI, Scale, Speechmatics, OpenAI ads | Added B43-B46 |
| 2026-12-01 | 1 | Schedulers | Kubernetes GPU fragmentation bin packing MostAllocated Kueue 2026 | Kueue admits on aggregate quota, so an 8-GPU pod can be admitted with 4+4 free and still not schedule; NVIDIA added bin-packing to Volcano; Dynamic Resource Allocation (DRA) is the new GPU request model; Cast AI reports 5% average GPU utilisation | snippets: kueue.sigs.k8s.io all-or-nothing, developer.nvidia.com Volcano post, cast.ai, alexandre-vazquez.com DRA | B43 uses the Kueue 4+4 case; added B47 DRA |
| 2026-12-01 | 2 | KubeCon talks | KubeCon 2026 AI inference llm-d inference gateway disaggregated serving | llm-d joined the CNCF Sandbox in March 2026 (1.0 in October 2026): prefill and decode on separate GPU pools, KV-cache-aware routing; KubeCon NA 2026 talk on AI gateways with model routing and inference scheduling; CNCF says 82% use Kubernetes for AI but 7% deploy daily | snippets: spheron.network, qovery.com, sessionize KubeCon NA 26, Forbes KubeCon EU 2026 | Added B48 llm-d and inference gateway |
