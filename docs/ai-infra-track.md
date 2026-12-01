# AI / LLM infra track

Goal: use the exam topics to build real LLM serving on Kubernetes.
Each exam topic gets one build step. Learn it for the exam, then use it here.

## Map: exam topic to LLM build

| Exam topic | LLM build step |
| --- | --- |
| Workloads, Deployments | Run a small model server (Ollama or llama.cpp) |
| ConfigMap, Secret | Model name, settings, API keys |
| Storage, PV, PVC | Keep model files on a volume, not in the image |
| Scheduling, taints, affinity | Pin model pods to GPU nodes only |
| Resource requests and limits | Memory and GPU sizing, avoid OOM kills |
| Services, Ingress, Gateway API | One front door for the model API |
| HPA | Scale on load (later KEDA for queue depth) |
| Troubleshooting | Debug Pending pods, OOMKilled, slow model load |
| RBAC | Who can deploy models |
| NetworkPolicy (CKS) | Only the gateway can reach the model |
| Pod Security, seccomp (CKS) | Lock down the model container |
| Image scanning, Trivy (CKS) | Scan model server images |
| Falco, audit logs (CKS) | Watch for odd behaviour in model pods |

## Stages

| Stage | Where | What |
| --- | --- | --- |
| 1 | kind on Colima, CPU only | Small model behind a Service, volume, Ingress |
| 2 | kind | Add HPA, NetworkPolicy, RBAC, Pod Security |
| 3 | kind | vLLM (CPU) or KServe, compare with plain Deployment |
| 4 | Cloud GPU cluster (EKS) | GPU nodes, NVIDIA device plugin, real vLLM |
| 5 | Cloud | Queue and batch with Kueue or KubeRay, cost limits |

kind has no GPU. Stages 1-3 use small models on CPU. Stage 4 costs money, so set a budget alarm first and tear down after each session.

Tool names above are from memory. Check each against its current docs before building.

## Rule

Every stage ends with a runnable manifest in `ai-infra/` and a short note on what broke.
