"""Turn the B60 idle-report samples (DCGM SM activity per pod over time) into an hourly series of GPUs
actually used, so commitments are sized to use, not to allocation. Status: unit tested.

  python3 gpu/cost/usage_to_demand.py finops/gpu-idle/fake/samples.json > used.json
"""

import json
import math
import sys


def hourly_used(samples, step_s=300):
    """GPUs used per hour = sum over pods of gpus x mean SM activity in that hour, rounded up."""
    buckets = {}
    for s in samples:
        gpus = int(s["labels"].get("gpus", "1"))
        h = s["ts"] // 3600
        buckets.setdefault(h, []).append(gpus * s["sm_active"] * step_s / 3600)
    if not buckets:
        return []
    return [math.ceil(round(sum(buckets.get(h, [])), 6)) for h in range(min(buckets), max(buckets) + 1)]


def hourly_allocated(samples, step_s=300):
    buckets = {}
    for s in samples:
        h = s["ts"] // 3600
        buckets.setdefault(h, 0.0)
        buckets[h] += int(s["labels"].get("gpus", "1")) * step_s / 3600
    return [math.ceil(round(buckets.get(h, 0), 6)) for h in range(min(buckets), max(buckets) + 1)] if buckets else []


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(json.dumps(hourly_used(json.load(f))))
