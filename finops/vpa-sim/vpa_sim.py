#!/usr/bin/env python3
"""Model of the Vertical Pod Autoscaler recommender (B95).

Constants were read from kubernetes/autoscaler master on 2026-12-01. That is a
snapshot, so it can change. This is a model, not the real recommender: it
skips histogram buckets (5% growth) and uses exact weighted percentiles.
Nothing here was compared with a running VPA.
"""
import argparse
import json
import sys

SAFETY_MARGIN = 0.15
MIN_CPU_MILLI = 25
MIN_MEM_BYTES = 250 * 1000 * 1000
P_LOWER, P_TARGET, P_UPPER = 0.50, 0.90, 0.95
HALF_LIFE_HOURS = 24
MEM_INTERVALS_KEPT = 8
MIB = 1024 * 1024


def decay_weight(age_hours):
    return 0.5 ** (age_hours / HALF_LIFE_HOURS)


def weighted_percentile(samples, p):
    """samples: list of (value, weight). Returns the value at percentile p."""
    if not samples:
        return 0.0
    ordered = sorted(samples, key=lambda s: s[0])
    total = sum(w for _, w in ordered)
    if total <= 0:
        return 0.0
    goal = p * total
    run = 0.0
    for val, w in ordered:
        run += w
        if run >= goal:
            return float(val)
    return float(ordered[-1][0])


def upper_multiplier(confidence):
    return 1.0 + 1.0 / confidence


def lower_multiplier(confidence):
    return (1.0 + 0.001 / confidence) ** -2


def oom_sample(request, peak):
    base = max(request, peak)
    return max(base + 100 * MIB, 1.2 * base)


def recommend(cpu_samples, mem_peaks, history_days):
    """cpu_samples: [(millicores, weight)]. mem_peaks: daily peak bytes."""
    conf = max(history_days, 1e-6)
    cpu_t = weighted_percentile(cpu_samples, P_TARGET) * (1 + SAFETY_MARGIN)
    cpu_l = weighted_percentile(cpu_samples, P_LOWER) * (1 + SAFETY_MARGIN)
    cpu_u = weighted_percentile(cpu_samples, P_UPPER) * (1 + SAFETY_MARGIN)
    peaks = [(p, 1.0) for p in list(mem_peaks)[-MEM_INTERVALS_KEPT:]]
    mem_t = weighted_percentile(peaks, P_TARGET) * (1 + SAFETY_MARGIN)
    mem_l = weighted_percentile(peaks, P_LOWER) * (1 + SAFETY_MARGIN)
    mem_u = weighted_percentile(peaks, P_UPPER) * (1 + SAFETY_MARGIN)
    um, lm = upper_multiplier(conf), lower_multiplier(conf)
    cpu_u *= um
    mem_u *= um
    cpu_l *= lm
    mem_l *= lm
    return {
        "cpu_lower_milli": max(cpu_l, MIN_CPU_MILLI),
        "cpu_target_milli": max(cpu_t, MIN_CPU_MILLI),
        "cpu_upper_milli": max(cpu_u, MIN_CPU_MILLI),
        "mem_lower_bytes": max(mem_l, MIN_MEM_BYTES),
        "mem_target_bytes": max(mem_t, MIN_MEM_BYTES),
        "mem_upper_bytes": max(mem_u, MIN_MEM_BYTES),
        "history_days": history_days,
    }


def apply_pod_minimum(containers):
    """The minimum is per pod, shared across containers: scale up pro rata."""
    cpu = sum(c["cpu"] for c in containers)
    mem = sum(c["mem"] for c in containers)
    fc = MIN_CPU_MILLI / cpu if 0 < cpu < MIN_CPU_MILLI else 1.0
    fm = MIN_MEM_BYTES / mem if 0 < mem < MIN_MEM_BYTES else 1.0
    if cpu == 0 or mem == 0:
        return containers
    return [{"cpu": c["cpu"] * fc, "mem": c["mem"] * fm} for c in containers]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("usage", help="JSON: {cpu_milli:[...hourly], mem_peaks:[...], history_days:N}")
    a = ap.parse_args(argv)
    with open(a.usage) as f:
        d = json.load(f)
    n = len(d["cpu_milli"])
    cpu = [(float(x), decay_weight(n - 1 - i)) for i, x in enumerate(d["cpu_milli"])]
    r = recommend(cpu, d.get("mem_peaks", []), d.get("history_days", n / 24))
    json.dump(r, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
