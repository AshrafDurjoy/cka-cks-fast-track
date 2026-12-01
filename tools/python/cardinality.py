"""Metric cardinality estimator for the B53 lesson. Status: unit tested.

Every distinct label combination is a new time series, so series grow as the PRODUCT of label value
counts. Labels holding IDs (user, request, trace) have no upper bound and must never be metric labels;
put them on traces or logs instead.

  python3 -m tools.python.cardinality method=5 code=6 route=40 request_id=100000 --budget 2000
"""

import argparse
import math

UNBOUNDED = {"user_id", "request_id", "trace_id", "span_id", "session_id", "email", "ip", "url"}


def worst_case(counts):
    return math.prod(counts.values()) if counts else 1


def observed(samples):
    return len({tuple(sorted(s.items())) for s in samples})


def distinct_values(samples):
    seen = {}
    for s in samples:
        for k, v in s.items():
            seen.setdefault(k, set()).add(v)
    return {k: len(v) for k, v in seen.items()}


def flag(counts, max_values=100):
    out = {}
    for k, n in counts.items():
        if k in UNBOUNDED:
            out[k] = "unbounded identifier: move to traces or logs"
        elif n > max_values:
            out[k] = f"{n} values (over {max_values}): aggregate or drop"
    return out


def drop_plan(counts, budget):
    """Drop the largest labels first until the worst case fits the budget (fewest drops)."""
    keep = dict(counts)
    drop = []
    while worst_case(keep) > budget and keep:
        k = max(keep, key=keep.get)
        drop.append(k)
        del keep[k]
    return drop


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="+", help="name=distinct_count")
    ap.add_argument("--budget", type=int, default=10_000)
    a = ap.parse_args()
    counts = {k: int(v) for k, v in (x.split("=", 1) for x in a.labels)}
    print("worst case series:", worst_case(counts))
    print("flags:", flag(counts))
    print("drop to fit budget:", drop_plan(counts, a.budget))
