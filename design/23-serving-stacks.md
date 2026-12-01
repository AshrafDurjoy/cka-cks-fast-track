# Design 23: choosing an LLM serving stack

Status: not run. 30-minute spoken design. The decision rules are in `tools/python/stack_choice.py` (tested); every threshold is an assumption from snippets, not checked.

## The two choices

1. **Engine** (what runs the model on the GPU): vLLM or SGLang.
2. **Stack** (what runs the engines on Kubernetes): a plain Deployment behind the gateway, KServe, llm-d, NVIDIA Dynamo, with LeaderWorkerSet underneath when a replica spans nodes.

## Engine

| Signal | vLLM | SGLang |
| --- | --- | --- |
| Most requests share a long prefix (system prompt, tool block, chat history, RAG document) | good (prefix caching) | better: RadixAttention reuses it; one 2026 comparison puts the line near 60% overlap (sweep 60) |
| Unique one-shot prompts, batch throughput | better | good |
| Non-NVIDIA hardware, widest model coverage, simplest operations | better | narrower |

## Stack

| Situation | Choose | Why | Lab |
| --- | --- | --- | --- |
| A few replicas, steady traffic, small team | Deployment + gateway | fewest moving parts; budgets and fallback in the gateway | `ai-infra/llm-gateway` |
| Many small models, bursty, idle often | KServe Serverless | standard API, scale to zero, canaries; accept the cold start | `ai-infra/kserve` |
| Many replicas, shared prefixes | llm-d | KV-cache-aware routing (98% vs 67% hit rate in our simulation) | `ai-infra/llm-d` |
| Long prompts, tight TTFT, large scale | llm-d or Dynamo with disaggregated prefill and decode | prefill is compute bound, decode memory bound; size pools apart. Start aggregated first (Dynamo docs advice, sweep 53) | `design/21-serving-sizing.md` |
| A replica needs more GPUs than one node | LeaderWorkerSet under any of the above | group as a unit; spare groups for availability | `ai-infra/lws` |

## Worked cases (run them)

```bash
python3 -m tools.python.stack_choice                                       # 8B, 2 replicas: vllm, deployment+gateway
python3 -m tools.python.stack_choice --traffic bursty --scale-to-zero      # kserve-serverless
python3 -m tools.python.stack_choice --params-b 70 --gpus-per-replica 4 --replicas 8 --prefix-reuse 0.7   # sglang, llm-d
python3 -m tools.python.stack_choice --params-b 405 --gpus-per-replica 16 --replicas 4 --prompt-tokens 8000 --ttft-ms 300 --team-size 8
```

## Trade-offs to say out loud

- Every layer you add (router, disaggregation, multi-node) needs people who can debug it at 3 am; the chooser warns when the team is two people or fewer.
- Switching engines is cheap (same OpenAI-style API); switching stacks is not (CRDs, runbooks, dashboards). Pick the stack for next year's scale, the engine for this month's traffic.
- Measure before splitting: TTFT p95 by prompt length and KV cache hit rate tell you whether disaggregation or cache routing will pay.

## Sources

- `tools/python/stack_choice.py` and tests (this repo); SGLang vs vLLM comparisons (snippets, sweep 60); Dynamo v1.6 docs and guides (snippets, sweep 53); LWS v1.0 docs (opened, sweep 55); KServe v0.21 (snippets, sweeps 21 and 38).
