# Stage 1: serve a small model on kind

Status: written, NOT RUN. Run it on your Mac and record real numbers below.

```bash
make lab-up
make ai-up
kubectl -n llm port-forward svc/ollama 11434:80
bash ai-infra/stage1-ollama/run.sh lock     # NetworkPolicy
```

Ask the model (second shell, while the port-forward runs):

```bash
curl -s localhost:11434/api/generate -d '{"model":"qwen2.5:0.5b","prompt":"Say hi","stream":false}'
```

What each file teaches (exam topic -> use):
- `pvc.yaml`: storage. Model files live on a volume, not in the image.
- `deployment.yaml`: workloads, requests and limits, readiness probe. `Recreate` because the volume is ReadWriteOnce.
- `service.yaml`: Services.
- `networkpolicy.yaml`: CKS network policy. Only `role=client` pods may call the model.
- `namespace.yaml`: Pod Security label (baseline).

Measure and record (do not guess):

| What | Value | Date |
| --- | --- | --- |
| Time to pull model | | |
| First response time | | |
| Tokens per second (CPU) | | |
| Memory used by pod (`kubectl top`, needs metrics-server) | | |

Next (stage 2): HPA on CPU, RBAC for who may deploy, Pod Security `restricted`, Ingress.
Check first: the image `ollama/ollama` and the model name `qwen2.5:0.5b` are from memory.

## Sources

- Ollama documentation (model library and Docker image): not opened this cycle, not checked. Superseded by `ai-infra/llamacpp` as the main serving lesson.
