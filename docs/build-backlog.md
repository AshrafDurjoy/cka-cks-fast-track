# Build backlog

The single work queue for building this repo. It connects the goal, roadmap, plan, research and conventions. The build loop takes the first `todo` item, builds it, sets it to `written`, and commits. A human sets `run YYYY-MM-DD` after running it on the personal Mac.

## Sources of truth (in order, higher wins)

1. `GOAL.md`: goal, phases, gates, learning order.
2. `docs/roadmap.md`: modules M01-M33 and gates.
3. `docs/30-day-plan.md`: day-by-day holiday plan. Every item below names the plan day that needs it.
4. `docs/employers.md`: real employers by track.
5. `docs/research/*`, `docs/ad-count-2026-12.md`: evidence. Read only.
6. `docs/conventions.md`: how every file is written (scenario layout, script rules, labels).

Public enterprise sources and the work-only checklist: `docs/enterprise-patterns.md`.

Older docs (`plan.md`, `study-plan.md`, `uk-market.md`, `frontier-labs-london.md`, `ai-infra-track.md`) lose to the files above. Do not rewrite items 1-3 without asking Ashraf.

## Rules for every item

- Nothing is installed or run on the build laptop. Every file says `Status: not run`.
- Tests first: `verify.sh` before `solution.sh`; unittest or bats before tool code.
- Allowed checks on the build laptop: `shellcheck`, `python3 -m py_compile`, `terraform fmt -check`, YAML parse. Nothing that needs a cluster, network or install.
- Facts from opened official sources get `verified YYYY-MM-DD <source>`. Anything else is `not checked` or `snippet only`.
- Pay only where an ad printed it.
- No em dashes, no emojis, no employer material, no secrets.
- Commit with `git -c user.name="AshrafDurjoy" -c user.email="AshrafDurjoy@users.noreply.github.com" commit -- <paths>`. Check `git status` first. Do not push.

## Queue (in order)

Order follows the 30-day plan: what is needed earliest comes first.

| # | Item | Roadmap | Plan day | Done when | Status |
| --- | --- | --- | --- | --- | --- |
| B01 | Rework `cka/troubleshooting/08`-`15` to the convention (setup, verify, solution, reset, README sections, `kc` helper, namespaces `cka-ts-NN`) | M03 | 3, 4, 6 | `tests/scenarios.bats` structure checks would pass for them | written |
| B02 | Add `cka/troubleshooting/06` and `07` to close the numbering gap (pod crash from a bad command; image pull failure) | M03 | 2 | Same | written |
| B03 | `cka/workloads/` scenarios 01-06: rollout and rollback, probes, requests and limits, HPA, ConfigMap and Secret, node affinity and taints | M07 | 2, 6 | 6 scenarios to convention | written |
| B04 | `cka/storage/` scenarios 01-04: StorageClass and dynamic provisioning, access modes, reclaim policy, PVC Pending | M07 | 6 | 4 scenarios to convention | written |
| B05 | `observability/`: kube-prometheus-stack install script with pinned chart version, one PrometheusRule, alert fire-and-fix lesson, GPU metric names note (DCGM, not checked) | M05 | 5 | README, scripts, rule YAML parsed | written |
| B06 | `cka/cluster-admin/` scenarios on the kubeadm lab: etcd backup and restore, control-plane upgrade, worker upgrade, certificate expiry check, RBAC user via CSR | M06 | 8-11 | 5 scenarios, `Lab: kubeadm` | written |
| B07 | `cka/cluster-admin/` Helm, Kustomize, CRD and operator scenarios | M06 | 10 | 3 scenarios | written |
| B08 | CKA mock set: one own 2-hour timed set built from existing scenario folders, with a scoring sheet | M07 | 12-15 | `cka/mock/README.md`, runner list | written |
| B09 | `coding/`: Python practice set for days 1-30, pattern by pattern, each with a worked solution, a cold variant and unittest tests | M02, M19 | daily | 30 problems, tests compile | written |
| B10 | `gitops/`: GitHub Actions Terraform plan and apply workflow (OIDC, no stored keys), ArgoCD app-of-apps, one rollback lesson | M09 | 18 | Workflow and manifests parsed | written |
| B11 | `observability/` SLO, runbook template, incident write-up template, Argo Rollouts canary with an analysis that rolls back | M10 | 19 | Same | written |
| B12 | Security lesson for Project 1: IRSA, Pod Security restricted, image scan in CI (reference `cks/`) | M11 | 20 | Lesson plus CI step | written |
| B13 | `ai-infra/llamacpp/`: llama.cpp server on kind, weights volume, Ingress, HPA, `tools/python/bench.py` run sheet, capacity maths lesson | M12 | 22 | Manifests parsed, lesson written | written |
| B14 | `gpu/`: optional GPU session 1 runbook (budget first, one GPU node, device plugin, vLLM, bench, destroy) and GPU scheduling concepts note for when it is skipped | M13 | 23 | Runbook with cost and teardown steps | written |
| B15 | Project 2 sandbox proof: deny-test script per guardrail in `terraform/modules/ai-guardrails` | M14 | 24 | Script and expected AccessDenied list | written |
| B16 | `distsys/`: Raft, replication, failure modes, how etcd uses Raft, with a small runnable Python model and tests | M15 | 25 | Tests compile | written |
| B17 | Linux and networking depth lesson: processes, memory, `strace`, `tcpdump`, conntrack, trace one request through a kind node | M04, M26 | 25 | Lesson with commands | written |
| B18 | `tools/go/`: Go taster, Kubernetes API CLI that lists pods and GPU allocation, with tests | M16 | 26 | `go vet` not run, files written | written |
| B19 | `docs/interview-questions.md`: 30 questions with "listen for" lines, at least 8 on serving and GPU; `design/` 3 system designs with a 40-minute script each | M17 | 27, 28 | 30 questions, 3 designs | written |
| B20 | CKS remaining domains (cluster-hardening, system-hardening, supply-chain, runtime) and the missing READMEs for `cks/cluster-setup/03`, `04`. Low priority: CKS is deferred until 5 ads name it | phase 1+ | none | To convention | written |
| B21 | Phase 1 modules M19-M23 materials (GPU scheduling, Kueue, vLLM at scale, GPU cost) | M19-M23 | after day 30 | One folder each | written |
| B22 | Add a "Sources" section to every lesson README citing the public sources in `docs/enterprise-patterns.md` that it borrows from (open each source first; mark unopened ones not checked). Never employer material | all | all | Every lesson README has Sources | written |
| B23 | arm64 image check: list every pinned image in the repo (YAML, scripts, Helm values) in `docs/images.md`, and `tools/check-arm64.sh` (bats test first) that runs `docker manifest inspect` per image and prints arm64 yes/no. Mark each image "not checked" until run on the M1. Replace any image known to lack arm64 | all | none | Script plus table | written |
| B24 | Free M1 path for GPU and EKS lessons in `docs/m1-free-path.md` and `gpu/fake/`: fake GPUs in kind (patch node status with an `nvidia.com/gpu` extended resource, verify.sh first), Kueue and time-slicing practice on fake GPUs, llama.cpp native on Metal for serving, a fake metrics exporter for the GPU cost rules, and for EKS: kind plus `terraform test` mocks plus LocalStack community for IAM and S3 only (EKS in LocalStack is paid, not checked). Add a "Free M1 path" line to each paid GPU or EKS README | M13, M20-M23, M08 | none | Every paid lesson has a free path | written |
| B25 | M19 coding to interview level: `coding/phase1/` with 20 timed medium problems (Python, tests first), a Go set of 8 (`coding/go/`, table tests), a timing log template | M19 | months 2-4 | Tests and blanks | written |
| B26 | M24 interview loops: `docs/interview-loops.md` (loop stages per employer track from docs/employers.md, prep checklist per stage, debrief template, offer comparison table). No pay figures unless printed in an ad | M24 | months 2-4 | Templates | written |
| B27 | M25 coding gate: `coding/gate/` with 12 mediums in pairs, a 45-minute runner script, and a gate log (4 passes in a row) | M25 | months 5-12 | Runner plus tests | written |
| B28 | M26 Linux internals and network stack: `linux/deep/` lessons on cgroups v2, namespaces, TCP tuning and conntrack, eBPF basics, perf and flame graphs, each runnable in a Colima VM | M26 | months 5-12 | One lesson each | written |
| B29 | M27 system design: extend `design/` from 3 to 20 designs, each with requirements, numbers, diagram in text, trade-offs, failure modes, and a spoken-review checklist | M27 | months 5-12 | 20 designs | written |
| B30 | M28 Go Kubernetes controller: `tools/go/gpu-quota-controller` with controller-runtime, envtest-style tests written first (marked not run), CRD, README | M28 | months 5-12 | Controller plus tests | written |
| B31 | M29 training infrastructure basics: `ai-infra/training/` with PyTorch DDP on CPU (gloo) across 2 kind pods for the free path, checkpoint to a PVC and to S3 (LocalStack), NCCL concepts note, and the paid 2-node GPU run sheet | M29 | months 5-12 | Free run plus paid sheet | written |
| B32 | Ray on Kubernetes: `ai-infra/ray/` with KubeRay operator (pinned chart), a RayCluster on CPU in kind, Ray Serve deployment of a small model with autoscaling, Ray Train run with 2 CPU workers, Ray Data note, and the GPU variant marked paid. Tests first for manifests. Free on the M1 | phase 1-2 | months 2-4 | Serve and Train both run on CPU | written |
| B33 | Slurm basics: `ai-infra/slurm/` with a local Slurm cluster in containers (controller, 2 workers) or Slinky/slurm-operator on kind (not checked which runs on arm64), sbatch, srun, partitions, GRES for GPUs (concept), fair share, and a Slurm vs Kueue vs Ray comparison table | phase 2 | months 5-12 | One job queued and run | written |
| B34 | Lab CI: `.github/workflows/labs.yml` that creates a kind cluster on ubuntu-latest and, per scenario, runs setup.sh, solution.sh, verify.sh, reset.sh; a matrix by domain; a script `scripts/run-scenario.sh` (bats test first) used by both CI and the M1. Unit tests job (python unittest, go test, shellcheck). Skip scenarios that need kubeadm or GPUs with a reason | all | now | First real run of every scenario | written |
| B35 | Portfolio packaging: `portfolio/01-ai-ready-eks`, `02-guardrails-module`, `03-incident-playbook`, `04-tools` per GOAL.md, each README with a text diagram, one-command up and down (Makefile targets), a numbers table to fill, a failure write-up section, and links to the lessons it draws on | GOAL portfolio | days 21-30 | 4 project READMEs plus make targets | written |
| B36 | AI for ops: `ai-infra/aiops/` with an alert triage service (Alertmanager webhook to a local llama.cpp model, prompt with runbook and recent events, posts a summary; tests first with a fake model) and a read-only kubectl agent (allow-listed verbs, audit log, tests that deny writes) | AIO 5 ads | phase 1 | Free on M1 | written |
| B37 | Multi-cloud Terraform: `terraform/gke-lab` and `terraform/aks-lab` with budget alarm, private cluster, workload identity, a GPU node pool at 0, and `terraform test` with mock providers; README comparing EKS, GKE, AKS | GCP 7, Azure 7 | phase 1 | fmt and tests, plan-only | written |
| B38 | Ansible: `labs/ansible/` playbook that prepares kubeadm nodes (containerd, sysctls, kubelet), a role with Molecule (docker driver) tests, idempotence check, inventory for the Colima or Multipass VMs | Ansible 6 | phase 1 | Molecule tests | written |
| B39 | Policy as code: `security/policy/` with Kyverno policies (no latest tag, required labels, signed images with cosign verifyImages, restricted Pod Security as policy) and `kyverno test` cases first; compare with OPA Gatekeeper | Security 8 | phase 1 | kyverno test cases | written |
| B40 | MLOps: `ai-infra/mlops/` MLflow tracking and model registry on kind, a small sklearn model trained and registered, served with KServe (CPU) or MLServer, a promotion step from staging to production by registry alias | MLO 2R 3N | phase 2 | Free on M1 | written |
| B41 | Rust taster: `tools/rust/podcount` CLI reading `kubectl get pods -o json` from stdin and printing counts by phase and namespace, with unit tests first (cargo test), README comparing to the Python and Go versions | Rust 4 | phase 2 | cargo test | written |
| B42 | Kits for M30-M33: `docs/open-source-first-pr.md` (finding good first issues in kubernetes, kueue, kuberay, dcgm-exporter, building and testing locally, PR etiquette), `docs/staff-stories.md` (scope, teams, money or hours saved, templates), `docs/mock-onsite.md` (a full loop script per track with timings and scoring) | M30-M33 | phase 2-3 | Templates | written |
| B43 | GPU bin-packing and fragmentation: `gpu/binpack/` simulator (tests first) comparing spread vs most-allocated for mixed 1-8 GPU jobs on 8-GPU nodes; kube-scheduler profile with NodeResourcesFit MostAllocated on nvidia.com/gpu; fake-GPU kind scenario; all six test levels per docs/test-strategy.md | Together AI ad | phase 1 | Free on M1 | written |
| B44 | LLM gateway service: `ai-infra/llm-gateway/` asyncio service in front of OpenAI-compatible backends: per-team token budgets, token bucket, least-loaded routing with fallback, streaming passthrough, /metrics; all six test levels | Scale ad | phase 1 | Free on M1 | written |
| B45 | Bare-metal Kubernetes: `labs/baremetal/` kubeadm or Talos on Lima VMs, MetalLB L2, local storage, node maintenance runbook, Cluster API note; all six test levels | Speechmatics ad | phase 2 | Free on M1 | written |
| B46 | Platform job API: `tools/go/jobapi/` Go HTTP API with a Backend interface (Kubernetes Job, Kueue, RayJob, Slurm) and fakes; all six test levels | Together AI ad | phase 2 | go test | written |
| B47 | Dynamic Resource Allocation (DRA) for GPUs: `gpu/dra/` concepts (DeviceClass, ResourceClaim, ResourceClaimTemplate, selectors with CEL), example claims for a whole GPU and a shared GPU, comparison with the device plugin `nvidia.com/gpu` model, a kind lab using the example DRA driver if it runs on arm64 (not checked); all six test levels | Sweep cycle 1: DRA is the new GPU request model (snippets, not opened) | phase 2 | Free on M1 if the example driver runs | written |
| B48 | Distributed inference: `ai-infra/llm-d/` concepts (prefill and decode disaggregation, KV-cache-aware routing, Gateway API Inference Extension InferencePool), a CPU-only kind lab routing between two llama.cpp pools by a simple cache-affinity rule (not real llm-d), the paid GPU path with llm-d well-lit paths, comparison of llm-d, NVIDIA Dynamo 1.0 and vLLM production stack (KV cache offload with LMCache) and with design 01 and B44; all six test levels | Sweep cycles 2 and 9: llm-d CNCF Sandbox 2026 (snippets) | phase 2 | CPU lab free, real llm-d paid | written |
| B49 | Supply chain attestations: extend `security/policy` and `security/ci-image-scan` with keyless cosign signing in GitHub Actions (OIDC), an SBOM (syft, SPDX) and SLSA provenance attached as attestations, Kyverno verifyImages rules that require both, and a VEX note; all six test levels | Sweep cycle 3: provenance plus SBOM enforced at admission (snippets) | phase 2 | Free on M1 except the CI signing step | written |
| B50 | Kubernetes v1.37 features lab (exam version): `cka/workloads/07-gang-scheduling-workload-api` (Workload and PodGroup, Beta), `08-hpa-scale-to-zero`, `09-in-place-resize-sidecar`; feature gates and field names to check against the v1.37 release blog before writing; all six test levels | Sweep cycle 5: v1.37 release blog (snippets) | phase 1 | Free on M1 if kind v1.37 image exists | written |
| B51 | AI infra interview pack: `coding/gpu_scheduler.py` (object-oriented cluster manager with a GPU-aware scheduler: add node, submit pod, pick node by fit and packing, evict, tests first), `design/21-serving-sizing.md` (70B model at 150 ms TTFT and 40 tokens/s: memory, tensor parallel, batching maths), `docs/interview-questions.md` additions (slow link in a 2,000-GPU job); all six test levels where they apply | Sweep cycle 7: reported interview questions (snippets) | phase 1 | Free | written |
| B52 | Golden path: `platform/golden-path/` Backstage software template that scaffolds a service (Dockerfile, Helm chart, CI with scan and sign, Argo CD Application) and a Crossplane Composition that gives the team a namespace with quota, NetworkPolicy and a database claim; template and composition rendered and tested offline; all six test levels | Sweep cycle 8: IDP and golden paths (snippets) | phase 2 | Free on M1 | written |
| B53 | OpenTelemetry: `observability/otel/` Collector on kind (OTLP in, traces to Tempo or Jaeger, metrics to Prometheus), traces through the LLM gateway and job API (span per backend call), a cardinality budget lesson (which labels explode series counts, a recording rule and a relabel drop), evaluation of the AIOps triage against past alerts; all six test levels | Sweep cycle 10: SREcon26 OpenTelemetry and cardinality themes (snippets) | phase 2 | Free on M1 | written |
| B54 | MCP for the platform: `ai-infra/mcp/` a small Model Context Protocol server (stdio and HTTP) exposing read-only platform tools (pod status via kagent allow-list, job status via jobapi, runbook search), with auth (validate token issuer per MCP 2026-07-28), per-tool allow-list, tool descriptions pinned and hashed against poisoning, results treated as untrusted, egress allow-list, audit log and tests; how a bank would govern it (tool registry, approvals); all six test levels | Sweep cycle 11: bank GenAI platform ads list MCP interfaces and AI controls (snippets) | phase 2 | Free on M1 | written |
| B55 | GPU networking for training: `gpu/networking/` concepts (NVLink inside a node, InfiniBand vs RoCEv2 between nodes, GPUDirect RDMA, EFA on AWS), NVIDIA Network Operator with SR-IOV and Multus, DRANET claims that pair a GPU with a NIC on the same PCIe root, nccl-tests bandwidth table, and the 'one slow link drags the job' interview answer; Multus secondary network lab on kind (free); all six test levels where they apply | Sweep cycle 12: RDMA on Kubernetes and DRANET (snippets) | phase 2 | Concepts and Multus free, RDMA paid | written |
| B56 | GPU fleet health automation: `gpu/fleet-health/` agent that parses XID and ECC errors from kernel logs and DCGM health output (fixtures in tests), decides healthy, drain or RMA, taints and cordons the node through an injectable client, writes an RMA record, and returns the node after diagnostics pass; Go or Python with tests first; ties to the bare-metal runbook (B45); all six test levels | Sweep cycle 14: neocloud fleet lifecycle and RMA roles (snippets) | phase 2 | Free on M1 with fake GPUs and fixtures | written |
| B57 | KServe on kind: `ai-infra/kserve/` RawDeployment InferenceService for the MLflow model from B40 (predictive), and an LLMInferenceService manifest for the llama.cpp or vLLM path with KEDA scale to zero and a canary split (field names to check against the KServe v0.21 docs first); compare with ai-infra/llm-d and llm-gateway; all six test levels | Sweep cycle 21: KServe v0.17 to v0.21 release blogs (snippets) | phase 2 | Predictive path free on M1; LLM path free on CPU if the runtime accepts llama.cpp (not checked) | written |
| B58 | Agent sandbox: `security/agent-sandbox/` install the SIG Apps Agent Sandbox controller on kind (quickstart), a gVisor RuntimeClass (CKS system hardening topic), a sandbox that runs untrusted generated code with no service account token, default-deny egress plus an FQDN allow-list, and an audit of what the agent ran; tie to ai-infra/aiops kagent and B54 MCP; all six test levels | Sweep cycle 22: Agent Sandbox SIG Apps project and agent isolation guides (snippets) | phase 2 | Free on M1 if gVisor runs on arm64 (not checked) | written |
| B59 | Control plane at scale: `cka/cluster-admin/09-api-priority-fairness` (a noisy client floods the API, protect system traffic with a FlowSchema and PriorityLevelConfiguration, read apiserver_flowcontrol metrics), etcd performance note (disk fsync latency, defrag, compaction, object count, watch cache), large-cluster limits and client 429 and Retry-After handling (v1.37 watch cache change), a Go client test that backs off on 429; all six test levels | Sweep cycle 23: Anthropic Kubernetes Platform and Cluster Infrastructure ads (snippets) | phase 2 | Free on M1 | written |
| B60 | GPU idle cost: `finops/gpu-idle/` a reaper that joins DCGM utilisation with pod owners and flags (then optionally scales down) GPU pods idle over a threshold, an allocated vs used cost report per team (OpenCost style allocation and usage numbers), a Prometheus rule for idle GPU hours; tests first with a fake metrics file; all six test levels | Sweep cycle 26: OpenCost inference cost tracking, idle GPU cost reports (snippets) | phase 2 | Free on M1 (fake metrics; real DCGM needs a GPU, see docs/m1-free-path.md) | written |
| B61 | Serving engine upgrade drill: `ai-infra/vllm-upgrade/` a compatibility checker (engine version vs CUDA runtime vs node driver vs GPU generation, table in a YAML file, tests first), a canary rollout of a new vLLM version with an eval gate (answer quality and p95 latency against the old version) and automatic rollback, notes on removed flags and memory defaults; all six test levels | Sweep cycle 30: vLLM 0.33 CUDA 13 only, breaking removals (snippets) | phase 2 | Checker free on M1; canary needs a paid GPU node (docs/m1-free-path.md) | written |
| B62 | Kueue topology and multi-cluster: `ai-infra/kueue-tas/` kind nodes labelled with fake block and rack labels, a Topology object and ResourceFlavor, a job that requires one rack and one that prefers one block (check placement), then MultiKueue with two kind clusters (manager dispatches to the worker with room); a placement checker script with unit tests first; all six test levels | Sweep cycle 32: Kueue TAS beta on by default, MultiKueue kind setup (snippets) | phase 2 | Free on M1 (two kind clusters, needs about 8 GB) | written |
| B63 | GPU buying mix: `gpu/cost/commit.py` break-even utilisation for a reservation vs on-demand, best mix of committed, capacity-block, on-demand and spot for an hourly demand curve (training checkpointed, inference steady), cost of idle commitment, tests first with fake price tables, a one-page memo template for a capacity request; design note for interviews; all six test levels | Sweep cycle 36: GPU procurement and FinOps blogs (snippets) | phase 2 | Free on M1 | written |
| B64 | v1.38 refresh (after 16 December 2026): move labs and the kubeadm drill to v1.38, a lab for Job spec.scheduling gang scheduling (replacing the B50 Workload lab if it graduates), two-phase eviction and DRA-aware preemption notes for GPU nodes, Node lifecycle conditions vs the B56 GPUHealthy condition; check every field with kubectl explain on the M1; all six test levels | Sweep cycle 37: v1.38 previews and KEPs (snippets) | phase 2 | Free on M1 | todo (deferred until v1.38 ships on 16 Dec 2026) |
| B65 | Multi-node serving: `ai-infra/lws/` LeaderWorkerSet on kind with a size-2 group (leader plus worker, placeholder CPU containers or vLLM CPU if it runs on arm64), kill the worker and watch the whole group restart, rolling update by group, a DisaggregatedSet with prefill and decode roles scaled separately; a group-failure simulator with tests first (why one dead worker takes the replica down, replicas needed for an availability target); all six test levels | Sweep cycle 39: LWS and DisaggregatedSet docs, vLLM and GKE multi-host guides (snippets) | phase 2 | Free on M1 with placeholder containers | written |
| B66 | Scale before the spike: `ai-infra/predictive-scaling/` a forecaster (seasonal naive plus headroom on an hourly request series, tests first with a synthetic weekly pattern) that writes desired replicas ahead of time, KEDA cron and Prometheus triggers combined, warm pool of pre-pulled GPU nodes (placeholder pods with low priority that are preempted), lead time maths (node boot plus image pull plus model load); all six test levels | Sweep cycle 49: CNCF predictive GPU autoscaling blog, GPU node start 3 to 5 times slower than CPU (snippets) | phase 2 | Free on M1 (placeholder pods on kind) | written |
| B67 | Serving stack decision guide: `design/23-serving-stacks.md` comparing KServe (B57), llm-d (B48), NVIDIA Dynamo (DynamoGraphDeployment, planner), LWS and DisaggregatedSet (B65) and a plain vLLM Deployment behind the gateway (B44): when to choose each, aggregated vs disaggregated, autoscaling signals, multi-node, ops cost; a decision-table checker with tests (inputs: model size, traffic shape, latency target, team size -> recommended stack and why); acceptance with three worked cases | Sweep cycle 53: Dynamo v1.6 docs and guides (snippets) | phase 2 | Free on M1 (doc and Python) | written |
| B68 | Live log hunt: `linux/deep/06-log-hunt/` a generator that writes a seeded broken system (app, nginx, kernel and journal-style logs over an hour, one root cause hidden among noise: disk full, OOM kill, clock skew, DNS timeout, certificate expiry, connection pool exhaustion), a question card, an answer key with the shortest command path (grep, awk, sort, uniq, journalctl-style filters), a grader that checks the root cause and timestamp, 20-minute timer; tests first; all six test levels | Sweep cycle 59: Jane Street production engineer live log debugging round (snippet) | phase 1 | Free on M1 (Python and shell only) | written |
| B69 | Kubeflow Trainer: `ai-infra/kubeflow-trainer/` install Trainer v2 on kind (pinned), a CPU TrainJob with torch distributed (2 nodes, gloo backend) using the ai-infra/training script, the initializer deadlock reproduced with a small quota and fixed with gang scheduling (Workload-aware scheduling or Kueue), upgrade note (finish MPI TrainJobs first); a manifest checker with tests first; all six test levels | Sweep cycle 63: Kubeflow CNCF graduation, Trainer v2.4 workload-aware scheduling (snippets) | phase 2 | Free on M1 (CPU torch on kind, if the trainer images have arm64; not checked) | written |
| B70 | Scheduler bake-off: `gpu/scheduler-bakeoff/` a kwok fake fleet of GPU nodes on kind (fake nvidia.com/gpu capacity, racks), one workload trace (gang training jobs, small inference pods, priorities), replayed under Kueue, Volcano and KAI Scheduler; a trace generator and a metrics script (queue wait p50 and p95, GPU allocation share, gang starvation, preemptions) with tests first; a decision note: which to choose and when (design 24); all six test levels | Sweep cycle 65: KAI, Volcano, Kueue comparison guides and a laptop kwok comparison lab (snippets) | phase 2 | Free on M1 (kwok fakes the GPUs) | written |
| B71 | Platform metrics: `platform/metrics/` dora.py computing the four keys (deploy frequency, lead time for changes, change failure rate, time to restore) from a git log plus deploy and incident event files, golden-path adoption share from the B52 catalog, a weekly report, tests first with fixture repos and events; a dashboard JSON for Grafana; all six test levels | Sweep cycle 68: platform engineering metrics and DORA guidance (snippets) | phase 2 | Free on M1 | written |
| B72 | Dependency and CI-host defence: `security/dependencies/` a checker that fails a repo unless Python requirements are hash-pinned (pip --require-hashes), npm uses a lockfile with ignore-scripts, new versions wait a minimum release age (for example 7 days), and CI jobs get short-lived OIDC credentials with no standing kubeconfig; an incident drill (a poisoned package lands: what to rotate, what to rebuild); tests first with fixture repos; all six test levels | Sweep cycle 69: axios, kube-health-tools, LiteLLM and agent-framework 2026 compromises (snippets) | phase 2 | Free on M1 | written |
| B73 | Incident evidence capture: `observability/incident-evidence/` capture.py copies events, pod and service state, endpoint slices, describe output and current plus previous logs of restarted pods into a checksummed folder with read-only kubectl calls (no Secrets, no write verbs), then a postmortem template that is filled from that folder; plus a break-it lab where a Service has no endpoints because of a selector or readiness mistake and the learner must show it from the evidence; tests first with a fake runner; all six test levels | Second 4-hour loop, cycle 1: postmortem guides say events expire after about an hour and a crashed container's logs are overwritten by the next restart (snippets, pages not opened) | phase 2 | Free on M1 | part 2 written (capture.py 12 tests, postmortem.py 12 tests, integration.sh); todo: no-endpoints lab, functional, e2e, acceptance, README |

## Done log

| Date | Item | Commit |
| --- | --- | --- |
| 2026-12-01 | `tools/python` tools with tests (M02 part) | 610cf8c |
| 2026-12-01 | Plan scenario references, module status, verified CKA facts | b3063b0 |
| 2026-12-01 | B01: troubleshooting 08-15 reworked to the convention | b723a15 |
| 2026-12-01 | B02: troubleshooting 06 and 07 added | 6a91d05 |
| 2026-12-01 | B03: workloads 01-06 | afd61f7 |
| 2026-12-01 | B04: storage 01-04 | c089de0 |
| 2026-12-01 | B05: observability stack, rules with tests, alert lesson, runbooks, GPU metrics | 70ce666 |
| 2026-12-01 | B06: cluster-admin 01-05 | 95dca73 |
| 2026-12-01 | B07: Helm, Kustomize, CRD scenarios | 8dc8998, f034490 |
| 2026-12-01 | B08: mock A, runner, scorer with tests | 0a61978 |
| 2026-12-01 | B09: coding practice set, 30 problems, tests, blank tool | 50493f5 |
| 2026-12-01 | B10: gitops (OIDC roles, workflow template, Argo CD app of apps, rollback lesson) | 27051a6 |
| 2026-12-01 | B11: SLO, burn-rate rules, runbook and incident templates, canary with analysis | d3b1a3b |
| 2026-12-01 | B12: security (Pod Security restricted, IRSA with terraform test, Trivy CI template) | ab62fef |
| 2026-12-01 | Enterprise patterns: public sources per lesson and a work-only checklist | 57c8fc0 |
| 2026-12-01 | B13: llama.cpp serving, download Job, GPU overlay, bench run sheet, capacity maths | 845a853 |
| 2026-12-01 | B14: GPU session 1 runbook, vLLM manifest with tests, concepts note, spend log | c2a0d60 |
| 2026-12-01 | B15: guardrail sandbox proof (deny-tests.sh, bats classifier tests, expected results) | 502cf63 |
| 2026-12-01 | B16: distsys Raft model with tests, quorum and failure modes lesson | 6e4253d |
| 2026-12-01 | B17: linux lesson (request trace, signals, OOM) with worksheet | eeecd24 |
| 2026-12-01 | B18: Go taster kgpu (pure functions with tests, client-go CLI) | d4d663f |
| 2026-12-01 | B19: 30 interview questions, 3 system designs | 7940e60 |
| 2026-12-01 | B20: CKS cluster-setup READMEs 03-04, first scenario in cluster-hardening, system-hardening, supply-chain, runtime | 181d5eb |
| 2026-12-01 | B21: Phase 1 GPU materials (time-slicing, Kueue, KEDA on queue depth, GPU cost rules) with tests | bfd2bd9 |
| 2026-12-01 | B22: Sources sections added to 61 lesson READMEs (all marked not checked unless opened) | b21a171 |
| 2026-12-01 | B23: arm64 image list and check script | ba0a307 |
| 2026-12-01 | B24: free M1 path doc, fake GPU scenario and exporter, floating tags pinned | f4b088d |
| 2026-12-01 | B25: M19 coding set, 20 Python mediums and 8 Go problems with tests, timing log | 01328af |
| 2026-12-01 | B26: M24 interview loops, prep checklist, debrief and offer templates | f881af4 |
| 2026-12-01 | B27: M25 coding gate, 6 pairs with tests, 45-minute runner with bats tests | 47fc259 |
| 2026-12-01 | B28: M26 linux/deep, 5 lessons (cgroups, namespaces, TCP and conntrack, eBPF, perf) | 88ef6c0 |
| 2026-12-01 | B29: M27 system design, 20 designs (parts in 2edb320, 0030d9b, c672c30) | 18965cd |
| 2026-12-01 | B30: M28 Go gpu-quota-controller (logic tested in 09d1968, wiring not compiled) | b641fe9 |
| 2026-12-01 | B31: M29 training basics, CPU DDP, manifest-last checkpoints, S3 sync, NCCL note, paid run sheet (part 1 in 14cdf2e) | b9f482e |
| 2026-12-01 | B32: Ray on Kubernetes, RayCluster, RayService, RayJob with Ray Train (part 1 in 8516c7c) | 655a574 |
| 2026-12-01 | B33: Slurm lab in Docker Compose, 2-node sbatch job, Slurm vs Kueue vs Ray | 2784c14 |
| 2026-12-01 | B34: lab CI on kind, run-scenario.sh (part 1 a11b198), SKIP-CI markers | ccf580c |
| 2026-12-01 | B35: portfolio READMEs for 4 projects, p1.sh, make p1 to p4 targets (part 1 e3d5ee3) | cd1fe5d |
| 2026-12-01 | B36: AIOps alert triage and read-only kubectl agent with tests (part 1 d56bc6a) | 152ab64 |
| 2026-12-01 | B37: GKE and AKS lab Terraform with mock-provider tests, EKS/GKE/AKS comparison (part 1 f9c2f5a) | ee09a48 |
| 2026-12-01 | B38: Ansible k8s_node role with Molecule tests (part 1 e0159f2) | b0faf4e |
| 2026-12-01 | B39: Kyverno policies with kyverno test cases, cosign verifyImages, Gatekeeper comparison | 39a629f |
| 2026-12-01 | B40: MLOps with MLflow registry, promotion gate with tests, serving by alias | 562b7ab |
| 2026-12-01 | B41: Rust podcount CLI with unit tests (not run: toolchain broken here) | 7187b05 |
| 2026-12-01 | B42: kits for M30-M33 (first open-source PR, Staff stories, mock onsite) | 4ad7f32 |
| 2026-12-01 | B43: GPU bin-packing simulator, gpu-pack scheduler, fragmentation scenario, six test levels (parts 5b4e257, eb7eb25) | f4f35d9 |
| 2026-12-01 | B44: LLM gateway with budgets, rate limits, routing, streaming, cost rules, six test levels (parts 3947f97, eccbe4f) | 5162078 |
| 2026-12-01 | B45: bare-metal Kubernetes on Lima, MetalLB, local-path, runbook, six test levels (part 1 86ba35d) | 1fd6b88 |
| 2026-12-01 | B46: Go job API over Kubernetes, Kueue and Slurm, six test levels (parts f57957f, 86eb5ee) | 286f63c |
| 2026-12-01 | B47: DRA DeviceClass, claims, shared claim, example driver install, six test levels (part 1 3b562fa) | 69dc323 |
| 2026-12-01 | B48: cache-affinity router, HTTP front, two llama.cpp pools, six test levels (part 1 d6bc766) | 96ebf51 |
| 2026-12-01 | B49: keyless signing, SBOM and SLSA attestations, Kyverno enforcement, VEX, six test levels (part 1 ec78cd7) | f0a8403 |
| 2026-12-01 | B50: v1.37 labs 07 gang scheduling, 08 HPA scale to zero, 09 sidecar resize, six-level map (parts 75eac0f, f8d4cce) | b13626d |
| 2026-12-01 | B51: AI infra interview pack, GPU scheduler, sizing calculator, design 21, questions 31-33 (parts 2ef45fb, f6a7bd0) | 3bf4326 |
| 2026-12-01 | B52: golden path, Backstage template, skeleton, renderer, Crossplane v2 TeamSpace, six-level map (parts d30c9ec, 4d77b6d) | c019605 |
| 2026-12-01 | B53: OpenTelemetry Collector, gateway tracing, OTLP exporter, cardinality estimator and rules, six-level map (parts f5af856, 3d5c48f) | 7a8fe16 |
| 2026-12-01 | B54: platform MCP server, controls, HTTP and stdio, read-only RBAC, governance, six-level map (parts 04efbd9, a958e7f) | c293f70 |
| 2026-12-01 | B55: GPU networking, all-reduce model, placement checker, DRA GPU plus NIC claim, Multus lab, concepts, six-level map (part 46d6c12) | cd78e91 |
| 2026-12-01 | B56: GPU fleet health, classifier, planner, agent, remediator, RBAC, six-level map (parts b65287e, df128c9) | f3986e7 |
| 2026-12-01 | B57: KServe raw with KEDA, serverless with canary, LLM KEDA sketch, replica calculator, six-level map (part c828e3b) | fb77e7a |
| 2026-12-01 | B58: agent sandbox, policy checker, gVisor RuntimeClass, Agent Sandbox template, pool and claim, six-level map (part 81dd31a) | f70925e |
| 2026-12-01 | B59: control plane at scale, APF scenario 09, Go 429 backoff client, etcd notes, six-level map (part 2dce437) | 53bac82 |
| 2026-12-01 | B60: idle GPU cost, SM-activity idle finder, reaper, team cost, rules, six-level map (parts bb65d56, 2e7cc9e) | 0f575d5 |
| 2026-12-01 | B61: engine upgrade drill, compat checker, canary gate, Argo Rollout, CPU drill, runbook, six-level map (parts 6d07c05, 869aeb0) | 493e623 |
| 2026-12-01 | B62: Kueue TAS lab, placement checker, MultiKueue manager and worker, six-level map (part 302329b) | 9f3ddbc |
| 2026-12-01 | B63: GPU buying mix, commit calculator, memo, usage join, design 22, six-level map (parts b5367e3, 7db84a7) | ad67043 |
| 2026-12-01 | B65: LWS and DisaggregatedSet lab, group availability model, six-level map (part a647c6d) | 7d588a8 |
| 2026-12-01 | B66: predictive GPU scaling, lead time, forecast, KEDA cron export, warm pool, six-level map (parts 830604a, e030d5b) | 03b75d4 |
| 2026-12-01 | B67: serving stack decision guide, design 23, stack chooser, six-level map | bcde5b2 |
| 2026-12-01 | B68: live log hunt, generator, grader, solver, answer key, six-level map (parts 2c44fc0, 35f3c6c) | 410b127 |
| 2026-12-01 | B69: Kubeflow Trainer TrainJob, deadlock checker, Kueue gang admission, six-level map (part 25ec071) | a1480d7 |
| 2026-12-01 | B70: GPU scheduler bake-off, trace, simulator, replay, kwok fleet, design 24, six-level map (parts b73640e, 4ce7188, 78e5a67) | 691f1bd |
| 2026-12-01 | B71: platform metrics, DORA four keys, adoption, git reader, weekly report, dashboard JSON, six-level map (parts fa94bc2, b4cd805) | ac7dc0d |
| 2026-12-01 | B72: dependency and CI-host defence, checker, fixtures, incident drill, six-level map | see git log |
