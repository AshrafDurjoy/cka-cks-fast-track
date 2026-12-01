# Free M1 path

Status: not run. Everything here runs on an M1 Mac with Colima and kind, at no cost. Facts marked "not checked" were not confirmed against an official source.

## What is free and what is not

| Lesson | Paid path | Free M1 path | What the free path cannot show |
| --- | --- | --- | --- |
| M08 `terraform/eks-lab` | Real EKS, budget alarm first | `terraform fmt`, `terraform validate`, `terraform test` with `mock_provider` (as in `gitops/github-oidc/tests`); cluster lessons on kind | Real AWS API errors, EKS add-on behaviour |
| M11 IRSA (`security/irsa`) | EKS OIDC provider | `terraform test` mocks; LocalStack community for IAM role and S3 calls (EKS in LocalStack is a paid tier, not checked) | Real token exchange from a pod |
| M13 `gpu/session-1` (vLLM) | One GPU node | `ai-infra/llamacpp` in kind on CPU, or llama.cpp native on the Mac with Metal (`brew install llama.cpp`, then `llama-server -m <gguf>`, not checked) | vLLM batching and GPU memory limits |
| M20 `gpu/scheduling` | Time-slicing on a real GPU | `gpu/fake/01-fake-gpu-node`, patch 16 instead of 4 to mimic 4x time-slicing | Memory contention between pods |
| M21 `gpu/kueue` | GPU nodes | Kueue in kind with fake GPUs: fully free | Nothing important |
| M22 `ai-infra/vllm-at-scale` | GPU nodes plus KEDA | KEDA in kind scaling llama.cpp on its queue metric (llama.cpp exposes `/metrics` with `--metrics`, metric names not checked) | Prefix caching, tensor parallel |
| M23 `gpu/cost` | DCGM exporter on GPU nodes | `gpu/fake/exporter.py` in a pod plus a ServiceMonitor; the recording rules and idle alert work unchanged | Real utilisation patterns |
| M29 training (B31) | 2 GPU nodes, NCCL | PyTorch DDP with the gloo backend on 2 CPU pods | NCCL, GPU interconnect |
| B32 Ray | GPU workers | KubeRay with CPU workers in kind | GPU scheduling inside Ray |

## Rules

1. Do the free path first. Spend on GPUs only to confirm what the free path could not show.
2. Every paid lesson README has a "Free M1 path" line pointing here.
3. Images must have arm64 builds: run `tools/check-arm64.sh --repo` once, and `--cluster` after each install (`docs/images.md`).
4. Colima size for the heavier labs (kube-prometheus-stack plus Kueue plus KEDA): `colima start --cpu 6 --memory 8 --disk 60` on a 16 GB Mac, `--memory 10` for KServe and MultiKueue (see `docs/lab-run-order-16gb.md`; 12 GB leaves macOS too little on 16 GB, sizes not measured).

## LocalStack

Community edition covers IAM, S3, STS and others for free (not checked per service). It does not give a real EKS cluster or GPUs. Use it for the S3 checkpoint step in B31 and for Terraform runs that only touch IAM and S3. Keep the image pinned and arm64-checked.
