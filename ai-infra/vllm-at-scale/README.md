# vLLM at scale: autoscale on queue depth, prefix caching, tensor parallel (Phase 1, roadmap M22)

Lab: EKS with GPU nodes (paid: budget alarm first, teardown after, see `gpu/session-1`)
Status: not run


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Scenario

Extend the GPU session 1 deployment (`gpu/session-1/vllm.yaml`) so it scales out when requests start queueing, reuses work for repeated prompt prefixes, and can spread a larger model across GPUs.

## Solution

```bash
# KEDA pinned from its releases page (not checked), then:
kubectl apply -f ai-infra/vllm-at-scale/scaledobject.yaml
kubectl -n gpu-serve get hpa                       # KEDA creates and drives an HPA
# load: run several copies of tools/python/bench.py at once and watch replicas rise
```

Server flags to try (names from memory, not checked against vLLM docs):

| Flag | Effect |
| --- | --- |
| `--enable-prefix-caching` | Reuses KV cache for prompts that share a prefix (system prompts, RAG templates) |
| `--tensor-parallel-size 2` | Splits one model across 2 GPUs on one node |
| `--max-num-seqs` | Cap on sequences batched together; trades latency for throughput |

## Explanation

| Choice | Why |
| --- | --- |
| Scale on `num_requests_waiting` | Waiting requests are the user-visible signal; CPU stays flat while the GPU is saturated |
| `minReplicaCount: 1` | A cold start loads weights and can take minutes; keep one warm for latency-sensitive models |
| `cooldownPeriod: 600` | Scale down slowly; flapping replicas waste the load time |
| Prefix caching | Cuts time to first token for repeated context at the cost of memory |
| Tensor parallel | Fits models bigger than one GPU; inter-GPU bandwidth becomes the bottleneck |

## Break it and redo

1. Set `threshold: "1"` and watch over-scaling during short bursts.
2. Remove `minReplicaCount` (scale to zero) and measure the first request's latency after idle.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same idea as scaling a queue-backed worker fleet on queue depth (SQS backlog per instance) rather than CPU, with warm pools to hide slow starts. Write the cost guardrail next to it: a max replica count is a spend limit.

## Sources

- vLLM production metrics and engine arguments docs, KEDA Prometheus scaler docs (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
