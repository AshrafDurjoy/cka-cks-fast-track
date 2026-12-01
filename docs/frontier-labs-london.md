# Frontier labs in London: what they hire for

> Status: snippet only. Superseded by `docs/employers.md` (Track L) and `docs/research/ads.md`, which opened the ads.

Source: web search snippets, 2026-12-01. Full ads not opened.

| Company | London role seen | What the snippet says | Pay seen |
| --- | --- | --- | --- |
| Anthropic | Staff/Senior Staff, Kubernetes Platform; Cluster Infrastructure; Infrastructure (Distributed Systems) | Owns the Kubernetes control plane for a very large compute fleet across clouds and datacentres. Cluster provisioning, lifecycle, automatic drain and recovery | 325k-485k base (third-party site, Staff+ level) |
| OpenAI | Software Engineer, Cloud Infrastructure; Platform Systems; ChatGPT Infrastructure | Build systems that create, configure and manage Kubernetes clusters, safe upgrades, distributed systems for training workloads | Not seen |
| NVIDIA | Senior Software Engineer, Kubernetes (DGX Cloud, Runtime, Scale) | Distributed systems, Kubernetes at scale, controllers for GPU runtime, performance | Not seen. Not confirmed to be London roles |
| Google DeepMind | Software Engineer, Model Inference; ML Accelerators | Model serving, accelerators | Only US ranges seen (174k-364k USD) |

## What this means

- These are software engineering roles, not operations roles. They are mostly Staff or Senior.
- They ask for Kubernetes internals: control plane, cluster lifecycle, upgrades, controllers, scale.
- The CKA and CKS prove you can operate Kubernetes. They do not alone get you into these roles.
- Coding depth and distributed-systems knowledge are the gap. Go is very likely needed for Kubernetes controllers (my inference, not in the snippets).

## Realistic path

| Step | Target | Skills |
| --- | --- | --- |
| 1 | Senior Platform / SRE at a UK bank or large tech | CKA, Terraform, GitOps, observability, Python |
| 2 | Platform or MLOps engineer on GPU Kubernetes | CKS, GPU scheduling, model serving, Go basics |
| 3 | Infra engineer at a frontier lab | Go, operators and controllers, distributed systems, Kubernetes internals |

Step 1 and 2 are weeks to months away. Step 3 is a multi-year move, with coding interviews.

## Add to the plan

- Go: write a small Kubernetes controller (operator) with controller-runtime.
- Read how the scheduler, API server and etcd work.
- Run GPU workloads and measure them.
