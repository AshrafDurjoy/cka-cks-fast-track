# 30 interview questions (scenario style)

Status: not run. Answer each out loud, no notes, 2 minutes, then check against the "listen for" line and the lesson. Plan day 28. Topic weights follow the 20-ad count (`docs/ad-count-2026-12.md`); 10 of the 30 are on serving and GPU.

## Kubernetes operations (6)

1. **A Deployment rollout has hung for 20 minutes. Walk me through it.** Listen for: `rollout status`, new ReplicaSet pods not Ready, readiness probe or image pull events, old pods still serving because of maxUnavailable, `rollout undo` as the fast fix. Lesson: `cka/troubleshooting/09`, `07`, `cka/workloads/01`.
2. **Pods are Running but the Service returns nothing.** Listen for: EndpointSlices empty means selector or readiness; endpoints present means targetPort or NetworkPolicy; test pod IP directly. Lesson: `cka/troubleshooting/05`, `11`, `13`.
3. **A node went NotReady at 3am.** Listen for: kubelet status and journal, disk or memory pressure conditions, container runtime, certificates, cordon and drain before fixing. Lesson: `cka/troubleshooting/01`, `02`.
4. **Upgrade a production cluster one minor version.** Listen for: release notes and API removals, back up etcd first, control plane then nodes, one minor at a time, drain respecting PodDisruptionBudgets, add-ons last. Lesson: `cka/cluster-admin/01`, `02`, `03`.
5. **etcd lost quorum. What now?** Listen for: what quorum means (majority), no writes, restore from snapshot into a new data dir, why 3 or 5 members, spread across zones. Lesson: `distsys/`, `cka/cluster-admin/01`.
6. **How do you give 20 teams a shared cluster safely?** Listen for: namespace per team, RBAC bound to identity-provider groups, ResourceQuota and LimitRange, NetworkPolicy default deny, Pod Security restricted, admission policies, cost allocation by labels. Lesson: `design/02-multi-tenant-cluster.md`.

## Linux and networking (4)

7. **Trace a request from a pod to a Service to another pod.** Listen for: DNS via resolv.conf, ClusterIP is virtual, kube-proxy iptables (or IPVS, eBPF) DNAT, conntrack, veth and routing, tools at each hop. Lesson: `linux/`.
8. **A container keeps dying with exit code 137.** Listen for: SIGKILL, usually OOMKilled against the cgroup limit, `describe pod` Last State, raise the limit or fix the leak, requests versus limits. Lesson: `linux/` (hog pod), `cka/workloads/03`.
9. **DNS works for some namespaces and not others.** Listen for: egress NetworkPolicy missing port 53 to CoreDNS, CoreDNS logs, stub domains, ndots. Lesson: `cka/troubleshooting/08`, `cka/networking/06`.
10. **What happens when you delete a pod?** Listen for: endpoints removed, preStop hook, SIGTERM, grace period, SIGKILL, why apps must handle SIGTERM. Lesson: `linux/`.

## Terraform, CI/CD and GitOps (4)

11. **How do pipelines get cloud credentials without stored keys?** Listen for: OIDC federation, trust policy `sub` scoped to repo and environment, separate plan and apply roles, approval gate configured in repo settings. Lesson: `gitops/github-oidc`.
12. **A `terraform plan` shows a resource will be replaced in production. What do you do?** Listen for: read why (forces replacement attribute), `moved` blocks or `state mv`, `prevent_destroy`, apply in a window with a rollback plan.
13. **GitOps rollback: command or commit?** Listen for: `git revert` so Git stays the source of truth, self-heal fights manual changes, emergency rollback then reconcile Git. Lesson: `gitops/01-sync-and-rollback`.
14. **How do you test a guardrail before it reaches production accounts?** Listen for: policy as code with unit tests, test OU, deny tests with positive controls, evidence for audit, staged promotion. Lesson: `terraform/modules/ai-guardrails/SANDBOX-PROOF.md`.

## Observability and SRE (4)

15. **Define an SLO for an internal API and alert on it.** Listen for: SLI as a ratio of good events, target and window, error budget in minutes, multiwindow burn-rate alerts, page on symptoms not causes. Lesson: `observability/slo`.
16. **Your on-call gets 40 alerts a night. Fix it.** Listen for: delete alerts with no action, move causes to tickets, every page has a runbook, tune `for:`, measure alert volume.
17. **A canary looks fine on CPU but users complain. Why?** Listen for: wrong analysis metric, use the SLO metric (5xx, latency), traffic split too small to see, compare canary and stable. Lesson: `observability/rollouts`.
18. **Write the first 5 lines of a post-incident review.** Listen for: impact in numbers, timeline in UTC, blameless cause chain, detection gap, actions with owners. Lesson: `observability/templates/incident.md`.

## Security (2)

19. **How does a pod get access to one S3 bucket and nothing else?** Listen for: IRSA or Pod Identity, trust scoped to one service account, least-privilege policy with no wildcard resource, no node-role sharing. Lesson: `security/irsa`.
20. **What does Pod Security `restricted` block, and how do you roll it out without breaking teams?** Listen for: privileged, root, host namespaces, capabilities, seccomp; roll out with `warn` and `audit` first, then `enforce`. Lesson: `security/pod-security`.

## Model serving and GPU (10)

21. **How much GPU memory does a 7B model need to serve?** Listen for: weights = params x bytes per param (about 14 GB at FP16, about 4 GB at 4-bit), plus KV cache that grows with context x concurrent requests, plus headroom. Lesson: `ai-infra/llamacpp` capacity maths.
22. **What is the KV cache and why does it limit concurrency?** Listen for: stored keys and values per token per layer, memory grows with context and batch, paged attention to reduce waste. Lesson: `ai-infra/llamacpp`, `tools/python/bench.py`.
23. **Users say the chatbot is slow. Which numbers do you look at?** Listen for: time to first token (prefill, queueing) versus tokens per second (decode), p95 not average, queue depth, batch size. Lesson: `tools/python/bench.py`.
24. **How would you autoscale an LLM inference service?** Listen for: CPU is the wrong signal, scale on queue depth or in-flight requests (KEDA), slow cold starts from model load, keep warm capacity, scale-to-zero trade-off. Lesson: `ai-infra/llamacpp` HPA note, roadmap M22.
25. **Two teams share four GPUs. How do you stop one taking all of them?** Listen for: Kueue quotas and fair share, ResourceQuota on `nvidia.com/gpu`, priority and preemption, time-slicing or MIG for small workloads. Lesson: `gpu/concepts.md`.
26. **A GPU pod is Pending. Debug it.** Listen for: no `nvidia.com/gpu` allocatable (device plugin), taint without toleration, all GPUs requested, wrong node selector, quota. Lesson: `cka/troubleshooting/15`, `tools/go/kgpu`.
27. **How do you know GPUs are being wasted?** Listen for: DCGM utilisation and memory metrics, requested-but-idle GPUs, idle alert, cost per team from labels, reclaim idle pods. Lesson: `observability/rules/gpu-health.yaml`, `gpu/concepts.md`.
28. **Cost per million tokens: how do you calculate and lower it?** Listen for: hourly price / (tokens per second x 3600) x 1M, batching raises throughput, quantisation, right-size GPU, spot for batch. Lesson: `gpu/session-1`.
29. **How do you let a regulated firm use hosted models safely?** Listen for: approved regions and models, private endpoints, invocation logging that cannot be turned off, data classification, cost tags, tested guardrails. Lesson: `terraform/modules/ai-guardrails`.
30. **Design the platform for 50 teams to deploy their own models.** Listen for: self-service with guardrails (CRD or templates), shared GPU pools with quotas, standard serving runtime, SLOs per model, observability and cost per team. Lesson: `design/01-model-serving-platform.md`.

## AI infrastructure additions (sweep cycle 7, reported questions)

31. **One slow network link is dragging a 2,000-GPU training job. How do you find it and what do you do?** Every step waits for the slowest rank at all-reduce, so one bad link sets everyone's step time. Find it: per-rank step and all-reduce arrival times (the straggler arrives last every step), `nccl-tests` all_reduce_perf between node pairs, NIC counters (errors, retransmits, link speed below spec), switch port errors. Act: cordon and drain the node, restart from the last checkpoint on a spare (design 13), open a hardware ticket with the evidence. Prevent: a burn-in NCCL test before a node joins a large job, and topology-aware placement (`gpu/networking`, B55).
32. **Size serving for a 70B model at 150 ms TTFT and 40 tokens/s.** See `design/21-serving-sizing.md` and `python3 -m tools.python.sizing`: FP8 on 2 GPUs meets decode and 32 streams; prefill of long prompts misses 150 ms, so add prefix caching, chunked prefill or a separate prefill pool.
33. **Design a GPU-aware pod scheduler as classes.** `coding/gpu_scheduler.py`: best fit to keep whole nodes free, minimal preemption of lower priority, a clear reason when nothing fits. Extend with topology and gang submit.

## Use

- Day 28 (plan): all 30, timed, record which ones you could not answer cleanly.
- Weekly after that: the 5 weakest, plus 2 new ones written from real ads.
