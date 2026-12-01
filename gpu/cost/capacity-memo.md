# GPU capacity request: {title}

Status: template filled by `python3 gpu/cost/commit.py ... --memo`. Review the numbers before sending.

## Ask

Commit to **{commit} GPUs** for the term. Run demand above that on {overflow_desc}.

## Evidence

- Demand series: {hours} hours, peak {peak} GPUs, median {median} GPUs (source: {source}).
- Break-even utilisation for a committed GPU: {break_even}. The chosen level is busy at least that share of hours.
- Expected cost over the series: {total}; committed GPU hours left idle: {idle}.

## Risk: prices fall after we commit

| On-demand price drop | Ideal commit | Extra cost if we keep {commit} |
| --- | --- | --- |
{regret_rows}

## Other options considered

- Short-term capacity (capacity blocks, flex-start) for training bursts instead of a larger commitment.
- Spot for checkpointed training only; never for latency-bound serving.

## Review

Re-run with the next quarter's used-GPU series (`gpu/cost/usage_to_demand.py`) before renewal.
