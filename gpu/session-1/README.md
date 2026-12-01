# GPU session 1: vLLM on one GPU, measured and costed (optional)

Lab: EKS sandbox (terraform/eks-lab) with one GPU node
Status: not run
Cost: real money from node start to `terraform destroy`. Time-box to 2 to 4 hours. Budget alarm first. This is your spend decision (plan day 23, roadmap M13).


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Scenario

Run the same benchmark as the CPU lesson (`ai-infra/llamacpp`) on one GPU with vLLM, and produce the numbers interviewers ask for: time to first token, p50 and p95 latency, tokens per second, GPU memory, and cost per million tokens. Then tear everything down and record the bill.

## Solution (the runbook, in order)

1. **Budget first:** `terraform -chdir=terraform/eks-lab apply -target=aws_budgets_budget.lab` if not already applied.
2. **Pick versions:** fill `gpu/session-1/versions.env` (device plugin chart version, GPU hourly price from the AWS pricing page). Pick a current `vllm/vllm-openai` tag and a small open model in `vllm.yaml`.
3. **Add the GPU node:** uncomment the `gpu` node group in `terraform/eks-lab/main.tf` (label `accelerator=gpu`, taint `nvidia.com/gpu`, tag `CostCentre`), `terraform apply`. Note the start time in `docs/gpu-spend.md`.
4. **Check GPU quota first:** new accounts often have a quota of 0 for GPU instance families (not checked); request an increase days before the session.
5. `gpu/session-1/run.sh preflight`, then `run.sh up`. The node should show `nvidia.com/gpu: 1` allocatable.
6. `run.sh bench`, with `RUNS=40`. Then repeat with concurrency (several bench processes at once) to see batching raise throughput.
7. Fill the table below.
8. `run.sh down`, re-comment the node group, `terraform apply` (or `terraform destroy` for the whole lab). Record the end time.
9. A day later, read the real cost from Cost Explorer and write it in `docs/gpu-spend.md`.

## Results (real numbers only)

| Date | GPU and instance | Model, dtype | max-model-len | Concurrency | TTFT p50 | Latency p95 | Tokens/s p50 | GPU memory used | Cost per 1M tokens (single stream) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

Compare with the CPU row in `ai-infra/llamacpp/README.md`.

## Explanation

| Part | What it does | Why |
| --- | --- | --- |
| NVIDIA device plugin (DaemonSet) | Tells the kubelet the node has `nvidia.com/gpu` devices | Without it the scheduler sees no GPUs. The GPU Operator also installs drivers and DCGM; the AL2023 NVIDIA AMI already has drivers (not checked) |
| `limits: nvidia.com/gpu: 1` | Asks for one whole GPU. GPUs are not shared by default | Time-slicing or MIG are needed to share (see `../concepts.md`) |
| Taint plus toleration plus `nodeSelector` | Only GPU workloads land on the GPU node | Expensive nodes stay busy with the right work |
| `--gpu-memory-utilization 0.90` | Share of GPU memory vLLM may take for weights plus KV cache | The rest is headroom; vLLM pre-allocates, so `nvidia-smi` looks full |
| `--max-model-len` | Longest prompt plus output | Caps the KV cache per request |
| `/dev/shm` as memory emptyDir | Shared memory for the inference workers | The container default is tiny |
| Cost per million tokens | price per hour / (tokens per second x 3600) x 1,000,000 | Single-stream is the worst case; batched throughput is the real figure |

## Break it and redo

1. Set `nvidia.com/gpu: 2` on a one-GPU node: the pod stays Pending with `Insufficient nvidia.com/gpu`.
2. Raise `--max-model-len` past what fits: read the vLLM startup error about KV cache memory.
3. Remove the toleration: Pending again, with the taint named in the event.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is a cost-control exercise as much as a GPU one: quota requests, a tagged node group that the guardrail module can enforce, a budget alarm, a time box and a teardown, and the real bill written down. That evidence chain is the story for an AI platform interview.

## Sources

- `NVIDIA/k8s-device-plugin` Helm chart, `vllm-project/vllm` OpenAI-compatible server docs, `NVIDIA/gpu-operator` docs (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
