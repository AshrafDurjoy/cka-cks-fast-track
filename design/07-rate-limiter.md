# Design 07: a distributed rate limiter

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Limit each API key to N requests per second across 50 gateway instances in 2 regions.
- Added latency under 2 ms p99; the limiter failing must not take the API down.
- Out of scope: billing for usage.

## Numbers

| Item | Working |
| --- | --- |
| Peak traffic | 100,000 requests per second |
| Keys | 200,000 active keys |
| State per key | about 50 bytes, so about 10 MB in total: fits in memory anywhere |
| Redis ops | 1 op per request, 100,000 ops/s: one Redis shard handles it (assumed), shard for headroom |

## Design

- Token bucket per key (as in `coding/design.py`): allows bursts up to the bucket size, refills at the rate.
- Central store: Redis cluster per region, keyed by API key, updated with an atomic script (read, refill, take).
- Local pre-check: each gateway keeps a small local bucket per key, syncing with Redis in batches to cut round trips (trades exactness for latency).
- Cross-region: split each key's limit between regions, or accept a small overshoot.
- Fail open with a local fallback limit if Redis is unreachable; alert.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Redis down | No global state | Fail open to local limits, alert |
| Hot key | One shard overloaded | Local buckets absorb it, shard by key hash |
| Clock skew | Wrong refills | Use the store's time, not the gateway's |
| Retry storms from clients | Load spike | Return 429 with Retry-After, add jitter guidance |

## Trade-offs

Exact global limits (central store, more latency) versus approximate (local buckets, overshoot); fail open (availability) versus fail closed (protection); token bucket versus sliding window.

## Spoken-review checklist

- [ ] Picked an algorithm and said why
- [ ] Gave the store size and ops numbers
- [ ] Said what happens when the store fails
- [ ] Handled multi-region

## Free on the M1

Build it: Redis in kind plus a small Python gateway, load from `tools/python/bench.py`.

## Sources

- Redis docs (scripting, cluster), Envoy global rate limit docs: not opened this cycle, not checked.
