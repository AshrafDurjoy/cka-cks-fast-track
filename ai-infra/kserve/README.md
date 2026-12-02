# KServe: standard model serving, KEDA scaling, scale to zero and canaries

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes for the predictive models (CPU, kind, needs network for the charts and the public model). The LLM path (`llmisvc.yaml`) needs a paid GPU node; see docs/m1-free-path.md. Namespace: `kserve-lab`.

## Why

KServe is the CNCF-incubating standard for serving models on Kubernetes, and inference platform ads name it with vLLM and KEDA. You should be able to say what it gives you, how it scales, and when you would pick something else.

## Steps

1. **Size it first.** `python3 -m tools.python.replicas --rate 20 --latency 1.5 --per-replica 8`. Little's law: in flight = rate x latency.
2. **Install.** Pin the four versions in `versions.env`, then `./install.sh` (cert-manager, Knative with Kourier, KEDA, KServe).
3. **Raw mode with KEDA.** `kubectl apply -f isvc-raw-keda.yaml` then `./verify.sh`. A plain Deployment that KEDA scales on CPU. It keeps one replica because RawDeployment cannot wake from zero on an HTTP request.
4. **Serverless mode.** `kubectl apply -f isvc-serverless.yaml`: Knative scales it to zero when idle and wakes it on the next request. `tests/e2e.sh` measures the cold start and checks the 10% canary.
5. **The LLM path.** Read `llmisvc.yaml`: an LLMInferenceService that KEDA scales on the vLLM waiting queue (KServe v0.21 `spec.scaling.keda`). Check every field with `kubectl explain` before using it on a GPU cluster.
6. **Compare.** Do acceptance item 4 out loud: KServe (standard API, scale to zero, canaries), `ai-infra/llm-d` (cache-aware routing, prefill and decode split), `ai-infra/llm-gateway` (team budgets, auth, fallback). They stack: gateway in front, KServe or llm-d behind.

## Cloud Foundation tie-back

Same choice as Lambda vs ECS vs EC2 in a landing zone: scale-to-zero saves money but adds a cold start, and a warm floor costs money but keeps the latency promise. Pick per workload, write the reason down.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- KServe v0.21 release blog and PR 5839 (direct KEDA scaling), KServe 0.15 install docs (no HTTP scale from zero in RawDeployment), Red Hat article on KServe with vLLM and KEDA: snippets in sweep cycles 21 and 38, not opened.
- Annotations, field names, chart names, install URLs and the Knative idle window: from memory, not checked.
