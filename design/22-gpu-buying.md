# Design 22: buying GPUs for 2,000-GPU training plus inference

Status: not run. 40-minute spoken design. Every number is an assumption; the calculator is `gpu/cost/commit.py` (tested).

## Requirements

- Steady inference: 300 GPUs around the clock, rising 5% a month, p95 latency target fixed.
- Training: a 1,500-GPU run for 6 weeks each quarter, plus research jobs of 8 to 256 GPUs most days.
- Budget owner wants a 12-month plan with risk shown, not one number.

## Capacity types (assumptions, check the price sheet)

| Type | Price vs on-demand | Fits | Risk |
| --- | --- | --- | --- |
| 1 to 3 year commitment | about 40 to 60% | steady inference floor | idle if demand falls or prices drop |
| Short reserved block (capacity blocks, flex-start: up to 7 days, up to 53% off on GKE, sweep 52) | discount for a fixed window | training bursts | must book ahead; window ends |
| On-demand | 100% | spikes, new launches | may be unavailable for big GPUs |
| Spot | about 30 to 40% | checkpointed training and batch only | evicted with little notice |

## Method

1. Build the hourly **used** GPU series from telemetry, not the allocated series (`gpu/cost/usage_to_demand.py` on the B60 export). Allocation includes idle notebooks and stuck jobs.
2. Break-even utilisation for a commitment = committed rate / on-demand rate (`commit.py`). With 1.5 vs 4.0 a committed GPU must be busy 38% of hours.
3. Commit near the (1 - break-even) quantile of used demand: here the inference floor plus the research base, not the quarterly 1,500-GPU peak.
4. Cover the quarterly run with a reserved block booked for its window; run checkpointed research on spot; on-demand for the rest.
5. Show regret: if on-demand prices fall 20% or 40% after signing, how much more you pay than the ideal commitment (`commit.py` prints it; the memo includes it).

## Unit economics

Cost per million output tokens = GPU price per hour / (tokens per second x 3,600 / 1,000,000) (formula from a 2026 GPU FinOps playbook snippet, sweep 54). At 4.0 per hour and 2,500 tokens/s per GPU: 4.0 / 9 = about 0.44 per million tokens. Report this per model to product teams; it is how serving cost meets revenue.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Committed to allocation, not use | Paying for idle | Size to the used series; reaper first (B60) |
| Prices fall after signing | Regret | Shorter terms, staged commitments, regret table in the memo |
| Block booked but the run slips | Paid idle window | Book after data and code freeze; have a backfill queue (Kueue) |
| Spot evicts a big run | Lost work | Spot only for checkpointed jobs with frequent saves (design 13) |

## Spoken-review checklist

- [ ] Used vs allocated, and why it changes the answer
- [ ] Break-even utilisation and the quantile rule with numbers
- [ ] A mix per workload type with the reason for each
- [ ] Regret and how to limit it
- [ ] Cost per million tokens for the serving side

## Sources

- `gpu/cost/commit.py`, `usage_to_demand.py` and tests (this repo); GKE flex-start discount and 7-day window (snippet, sweep 52); GPU procurement blogs (snippets, sweep 36); State of FinOps 2026 (98% of respondents manage AI spend) and the cost-per-million-tokens formula (snippets, sweep 54). All prices are assumptions, not checked.
