"""Availability of multi-node serving groups (LeaderWorkerSet replicas). Status: unit tested.

A replica is a leader plus workers sharing one sharded model; with group restart on failure, any pod
failing takes the whole group down for restart_s. With pod failures at rate 1/MTBF each, a group of S
pods fails at rate S/MTBF, so its availability is 1 / (1 + S x restart / MTBF). Capacity needs at least
`serving` groups up at once: a binomial over the replicas. Independent failures assumed (a whole rack
or zone failing breaks that; spread groups with topology rules).

  python3 ai-infra/lws/group_sim.py --serving 4 --size 8 --mtbf-days 30 --restart-min 10 --target 0.999
"""

import argparse
import math
import random


def group_availability(size, pod_mtbf_s, restart_s):
    return 1 / (1 + size * restart_s / pod_mtbf_s)


def at_least(k, r, a):
    return sum(math.comb(r, i) * a ** i * (1 - a) ** (r - i) for i in range(k, r + 1))


def replicas_needed(serving, target, size, pod_mtbf_s, restart_s, max_r=1000):
    a = group_availability(size, pod_mtbf_s, restart_s)
    for r in range(serving, max_r + 1):
        if at_least(serving, r, a) >= target:
            return r
    raise ValueError("target not reachable")


def simulate(size, pod_mtbf_s, restart_s, horizon_s, seed=0):
    """One group: exponential failure times for the group (rate size/MTBF), fixed restart. Fraction up."""
    rnd = random.Random(seed)
    t = up = 0.0
    while t < horizon_s:
        run = rnd.expovariate(size / pod_mtbf_s)
        up += min(run, horizon_s - t)
        t += run + restart_s
    return up / horizon_s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--serving", type=int, default=4)
    ap.add_argument("--size", type=int, default=8)
    ap.add_argument("--mtbf-days", type=float, default=30)
    ap.add_argument("--restart-min", type=float, default=10)
    ap.add_argument("--target", type=float, default=0.999)
    a = ap.parse_args()
    ga = group_availability(a.size, a.mtbf_days * 86400, a.restart_min * 60)
    r = replicas_needed(a.serving, a.target, a.size, a.mtbf_days * 86400, a.restart_min * 60)
    print(f"group availability {ga:.5f}; need {r} replicas ({r * a.size} pods) to keep {a.serving} up "
          f"{a.target:.3%} of the time")
