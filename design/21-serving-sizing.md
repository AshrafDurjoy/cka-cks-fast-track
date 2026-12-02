# Design 21: serving a 70B model at 150 ms time to first token and 40 tokens/s

Status: not run. 40-minute spoken design. The prompt is a reported interview question (sweep cycle 7, snippet). Every number below is a teaching approximation; the calculator is `tools/python/sizing.py` (tested).

## Requirements

- Open-weights 70B model (Llama-like: 80 layers, 8 KV heads with grouped-query attention, head size 128).
- Time to first token (TTFT) p95 under 150 ms for prompts up to 2,000 tokens; decode at least 40 tokens/s per stream; 32 concurrent streams at 4,096 tokens of context.
- Out of scope: training, fine-tuning.

## Numbers (say them out loud)

| Item | Working | Result |
| --- | --- | --- |
| Weights | 70B x 2 bytes (FP16) or x 1 byte (FP8) | 140 GB or 70 GB |
| KV cache per token | 2 x 80 layers x 8 KV heads x 128 x 2 bytes | 327,680 bytes, about 0.33 MB |
| KV cache per request at 4,096 tokens | 0.33 MB x 4,096 | about 1.34 GB |
| Usable memory, 2 x 80 GB GPUs at 90% | 144 GB minus 70 GB FP8 weights | 74 GB for KV cache, about 55 concurrent requests |
| Decode speed | Each token reads all weights: 70 GB / (2 x 3.35 TB/s x 0.6) | about 17 ms per token, about 57 tokens/s |
| Prefill for 2,000 tokens | About 2 x 70e9 x 2,000 FLOPs = 2.8e14; at an assumed 40% of 2 x 990 TFLOPs | about 0.35 s: misses 150 ms |

## Design choices

- FP8 weights on 2 GPUs with tensor parallel 2 meets decode and concurrency (`python3 -m tools.python.sizing` prints the same plan).
- TTFT is the hard part: prefill of long prompts is compute bound. Options: tensor parallel 4 or 8 for prefill speed; prefix caching so shared system prompts are not recomputed (ai-infra/llm-d showed 98% vs 67% hit rate in simulation); chunked prefill so long prompts do not block decode; disaggregated prefill and decode pools (llm-d, Dynamo) so prefill GPUs are sized for compute and decode GPUs for memory.
- Batching: continuous batching raises throughput but each extra stream slows every stream a little; cap batch size so per-stream decode stays above 40 tokens/s.
- Autoscale on queue depth and KV-cache use, not CPU (ai-infra/vllm-at-scale).

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| KV cache full | New requests queue or are preempted | Admission control, smaller context limits per tenant, KV offload to CPU |
| Long prompt burst | TTFT spikes for everyone | Chunked prefill, separate prefill pool |
| One GPU of the TP group fails | The whole replica is down | Several replicas, fast weight loading (design 06) |
| Cold start | Minutes to load 70 GB | Keep a warm minimum, cache weights on local NVMe |

## Trade-offs

FP8 (half memory, small quality risk, check with an evaluation set) vs FP16; bigger tensor parallel (faster prefill, more inter-GPU traffic, more GPUs idle at low load) vs more replicas; disaggregation (best latency at scale, more moving parts) vs one pool.

## Spoken-review checklist

- [ ] Weights, KV cache and concurrency maths with units
- [ ] Decode is memory bound, prefill is compute bound, and why that splits the design
- [ ] A concrete GPU count and dtype, with the TTFT gap named
- [ ] Prefix caching, chunked prefill and disaggregation as the TTFT levers

## Sources

- `tools/python/sizing.py` and its tests (this repo); KV cache and roofline reasoning from memory; vendor GPU figures (80 GB, 3.35 TB/s, 990 dense FP16 TFLOPs class) not checked.
