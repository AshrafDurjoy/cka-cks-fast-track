"""How many model-server replicas a request rate needs, and whether scale to zero is worth it.
Status: unit tested. Little's law: requests in flight = arrival rate x time in system. Each replica
serves `per_replica` at once (its concurrency or batch size); keep it below `target_util` so queues
stay short. Teaching model, not a capacity plan.

  python3 -m tools.python.replicas --rate 20 --latency 1.5 --per-replica 8
"""

import argparse
import math


def in_flight(rate_per_s, latency_s):
    return rate_per_s * latency_s


def replicas(rate_per_s, latency_s, per_replica, target_util=0.7, min_replicas=1, max_replicas=100):
    need = math.ceil(in_flight(rate_per_s, latency_s) / (per_replica * target_util)) if rate_per_s > 0 else 0
    return max(min_replicas, min(max_replicas, need))


def scale_to_zero_verdict(idle_fraction, cold_start_s, p99_budget_s, hourly_cost):
    saving = hourly_cost * 24 * idle_fraction
    if cold_start_s > p99_budget_s:
        return {"scale_to_zero": False, "saving_per_day": saving,
                "why": f"cold start {cold_start_s} s exceeds the {p99_budget_s} s latency budget; keep one warm"}
    return {"scale_to_zero": True, "saving_per_day": saving,
            "why": f"idle {idle_fraction:.0%} of the time and the first request can wait {cold_start_s} s"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=float, default=20)
    ap.add_argument("--latency", type=float, default=1.5)
    ap.add_argument("--per-replica", type=int, default=8)
    a = ap.parse_args()
    print(f"in flight {in_flight(a.rate, a.latency):.1f}, replicas {replicas(a.rate, a.latency, a.per_replica)}")
