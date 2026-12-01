# GPU scheduling concepts (read this if you skip the GPU session)

Status: not checked. From memory; confirm each against the NVIDIA and Kubernetes docs listed in `docs/enterprise-patterns.md` before quoting it.

| Concept | What it is | Interview point |
| --- | --- | --- |
| Extended resource `nvidia.com/gpu` | A countable resource the device plugin advertises per node | Requested in `limits`; whole numbers only |
| Device plugin | DaemonSet that finds GPUs and registers them with the kubelet | No plugin, no GPUs for the scheduler |
| NVIDIA GPU Operator | Installs driver, container toolkit, device plugin, DCGM exporter, feature discovery | One operator instead of hand-built AMIs |
| GPU Feature Discovery / Node Feature Discovery | Labels nodes with GPU model, memory, MIG capability | Lets you target `A100-80GB` versus `L4` with node affinity |
| Time-slicing | Several pods share one GPU in turns, no memory isolation | Good for dev and light inference, risky for noisy neighbours |
| MIG (Multi-Instance GPU) | Splits a large GPU into isolated slices with their own memory | Real isolation on supported GPUs; slice profiles are fixed |
| MPS | CUDA Multi-Process Service, concurrent kernels from several processes | Higher utilisation, weaker isolation than MIG |
| Taints, tolerations, node affinity | Keep non-GPU pods off GPU nodes, steer GPU pods on | `cka/troubleshooting/15-gpu-node-pinning`, `cka/workloads/06-affinity-spread` |
| Kueue | Job queueing, quotas per team, fair sharing and preemption | Stops one team taking every GPU (roadmap M21) |
| Gang scheduling | Start all workers of a distributed job together or none | Training jobs deadlock without it |
| DCGM exporter | GPU metrics for Prometheus | `observability/gpu-metrics.md` |
| Cluster autoscaler or Karpenter with GPU node pools | Add GPU nodes only when pods wait for them; scale to zero | The biggest cost lever |

Practice without a GPU: `tools/python/podhealth.py gpus` (GPU requests versus capacity), `cka/troubleshooting/15`, and the capacity maths in `ai-infra/llamacpp/README.md`.
