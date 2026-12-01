# llama.cpp serving on Kubernetes, with a measured benchmark

Lab: kind-cka (CPU). GPU overlay in `gpu/` for GPU session 1.
Status: not run. Plan day 22. Roadmap M12. Model serving is in 6 of the 20 counted ads. Replaces `../stage1-ollama` as the main serving lesson.

## Scenario

Serve a small open-weights model behind an OpenAI-compatible API on Kubernetes: weights on a PVC (not in the image), a one-off download Job, probes, resource limits, a Service, an Ingress and an HPA. Then measure it with `tools/python/bench.py` and explain the numbers with capacity maths.

## Solution

```bash
kubectl --context kind-cka apply -f ai-infra/llamacpp/base.yaml
kubectl -n llm edit configmap model-source              # set MODEL_URL to a small GGUF file
ai-infra/llamacpp/run.sh up                             # download Job, then the server
ai-infra/llamacpp/run.sh bench                          # 20 requests, prints TTFT, p50, p95, tokens/s
python3 -m unittest discover -s ai-infra/llamacpp/tests -t ai-infra/llamacpp
```

Try the API by hand:

```bash
kubectl -n llm port-forward svc/llama 8080:80 &
curl -s localhost:8080/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"local","messages":[{"role":"user","content":"Say hi"}],"max_tokens":20}'
curl -s localhost:8080/metrics | head          # Prometheus metrics, because of --metrics
```

## Run sheet (fill in real numbers only)

| Date | Model and quantisation | Context (`-c`) | Slots (`-np`) | Runs | TTFT p50 | Latency p95 | Tokens/s p50 | Pod memory (`kubectl top pod`) | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

Also record CPU cores and Colima memory, because the numbers mean nothing without the hardware.

## Explanation

| Part | What it does | Why |
| --- | --- | --- |
| PVC `models` + Job `download-model` | Weights live on a volume and are fetched once | Images stay small; a new model is a data change, not a build |
| `readOnly: true` mount | Server cannot change the weights | Safer, and lets several readers share a volume where the storage allows |
| `startupProbe` on `/health` | Gives the server time to load the model before readiness counts | Loading takes seconds to minutes; without it liveness or readiness would flap |
| `-c 4096` | Context length per request slot | Bigger context means more KV cache memory |
| `-np 2` | Parallel request slots (continuous batching of up to 2) | More slots raise throughput, split the context, and raise memory |
| `--metrics` | Prometheus endpoint | Hook for `observability/`: tokens per second, queue, slot use |
| `strategy: Recreate` | Old pod stops before the new one starts | ReadWriteOnce volume can only be mounted on one node |
| HPA on CPU | Teaching example of scaling | Real serving scales on queue depth or in-flight requests (KEDA, roadmap M22) |
| `gpu/` overlay | `nvidia.com/gpu: 1`, GPU node selector and toleration | The GPU version is a small patch, not a rewrite |

### Capacity maths (say these out loud in interviews)

Use `tools/python/bench.py` helpers and the model's `config.json` (values below are an invented example):

```python
from tools.python.bench import weights_gib, kv_cache_bytes_per_token
weights_gib(1.5e9, 0.56)                     # 1.5B params at about 4.5 bits (Q4_K_M) -> about 0.78 GiB
kv = kv_cache_bytes_per_token(layers=28, kv_heads=2, head_dim=128, dtype_bytes=2)   # 28,672 bytes
kv * 4096 * 2 / 2**30                        # 4096 context x 2 slots -> about 0.22 GiB
```

| Term | Plain meaning |
| --- | --- |
| Weights memory | Parameters x bytes per parameter. Quantisation (Q8, Q4) cuts bytes per parameter |
| KV cache | Saved keys and values for every token in every active request, so the model does not recompute them. Grows with context x slots |
| Batching | Serving several requests in one pass. Raises total tokens per second; each single request may get slower |
| TTFT | Time to first token: queueing plus reading the prompt (prefill) |
| Tokens per second | Decode speed after the first token, memory-bandwidth bound on most hardware |
| Cost per million tokens | Hourly price / (tokens per second x 3600) x 1,000,000. Measure with concurrency, or you overstate the cost |

## Break it and redo

1. Set `-c 65536` with the same memory limit and watch the pod get OOMKilled (exit 137). Explain it with the KV cache formula.
2. Point `MODEL_URL` at a file that does not exist and read the Job's failure.
3. Rebuild `server.yaml` from a blank file, timed, then run the tests.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Self-hosted models are where AI meets the landing zone: weights in an approved bucket with encryption and access logging, GPU node groups tagged to a cost centre (the guardrail in `terraform/modules/ai-guardrails`), private endpoints instead of public model APIs, and a pinned, scanned server image (`security/ci-image-scan`). The interview story is the platform around the model, not the model.

## Sources

- llama.cpp server README (`ggml-org/llama.cpp`, `tools/server`): opened 2026-12-01, only the option table loaded; flags, image tag and endpoints used here are not checked against it.
- Capacity formulas: standard transformer arithmetic, not checked against a specific source.
- See `docs/enterprise-patterns.md` for vLLM and KServe references for the GPU session.
