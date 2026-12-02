# NVIDIA Dynamo Snapshot: concepts

Dynamo Snapshot is NVIDIA's checkpoint/restore system for AI inference on Kubernetes. It cuts cold-start latency from minutes to seconds.

## How it works

1. **CRIU** (Checkpoint/Restore In Userspace) saves host state (CPU, memory, file descriptors)
2. **cuda-checkpoint** saves GPU state (device memory, contexts)
3. **Quiesce hooks** pause the inference worker after engine initialization but before distributed runtime startup, enabling clean checkpoints with no active network connections
4. **GPU Memory Service** decouples model weights from the CRIU checkpoint, enabling concurrent weight restoration over high-bandwidth paths (GPUDirect Storage, NVMe)

## Key optimizations

| Technique | Effect |
| --- | --- |
| KV cache release via CUDA Virtual Memory Management | Shrinks checkpoint by releasing KV cache memory before snapshot (Qwen3-0.6B: 190 GB to 6 GB) |
| Linux native AIO | Accelerates checkpoint write |
| Parallel memfd restore | Up to 7.9x speedup over upstream CRIU |
| Striped NVMe SSDs | Approaches speed-of-light restore times |

## Numbers (snippets, not verified)

| Metric | Value |
| --- | --- |
| gpt-oss-120b restore with striped NVMe | under 5 seconds |
| Qwen3-0.6B checkpoint reduction | 190 GB to 6 GB |
| EKS NVRx GPU fault recovery | 10 to 17 seconds |
| Cold start for inference on Kubernetes | 3 to 8 minutes typical |

## When to use

Checkpoint/restore is worth the complexity when:

- **Replicas > 1**: The one-time checkpoint overhead is amortized across replicas
- **Fast storage**: Restore time must beat cold start (NVMe > network storage)
- **Traffic spikes**: Faster scale-up during demand surges
- **GPU preemption**: Faster recovery after spot or capacity-block preemption

For single replicas with slow storage, cold start may be simpler.

## Tie to B66 warm pool

Checkpoint/restore and pre-pull warm pools solve the same problem (cold-start latency). Use checkpoint when restore time is less than image pull plus model load. The ckpt_model.py estimator compares both approaches.

## Sources

- NVIDIA developer blog: "Dynamo Snapshot: Fast Startup for Inference Workloads on Kubernetes" (headline read, Nov 2026)
- remio.ai: "Amazon EKS NVRx Training Cuts GPU Fault Recovery From Minutes to Seconds" (snippet)
- marktechpost.com: "NVIDIA AI Releases Dynamo Snapshot" (snippet)

Status: concepts only, not run. Real checkpoint/restore needs a GPU and the Dynamo Snapshot components.
