"""Scale before the spike: plan replicas per hour from a seasonal forecast, ordered one lead time early.
Status: unit tested.

Reactive: replicas for hour t are sized from demand seen at t - lead (it reacts, then waits for nodes).
Predictive: replicas for hour t are sized from the forecast for t (same hour last week, seasonal naive),
ordered lead hours before t so they are ready. Both add headroom. Teaching model; real systems blend
forecasts with KEDA triggers so surprises still scale.

  python3 ai-infra/predictive-scaling/forecast.py --weeks 3 --per-replica 10
"""

import argparse
import math

WEEK = 168


def seasonal_naive(history, t, season=WEEK):
    return history[t - season] if t >= season else history[-1] if history else 0


def _replicas(rate, per_replica, headroom, minimum=1):
    return max(minimum, math.ceil(rate * (1 + headroom) / per_replica))


def plan_reactive(demand, per_replica, lead_h, headroom):
    return [_replicas(demand[max(0, t - lead_h)], per_replica, headroom) for t in range(len(demand))]


def plan_predictive(demand, per_replica, lead_h, headroom, warmup_weeks=1):
    plan = []
    for t in range(len(demand)):
        if t < warmup_weeks * WEEK:  # no history yet: behave reactively
            plan.append(_replicas(demand[max(0, t - lead_h)], per_replica, headroom))
            continue
        # decided at t - lead_h using only history up to then; the forecast is last week's value at t
        expected = seasonal_naive(demand[: t - lead_h + 1], t)
        recent = demand[max(0, t - lead_h)]
        plan.append(_replicas(max(expected, recent), per_replica, headroom))
    return plan


def score(demand, plan, per_replica, start=0):
    short = sum(1 for d, r in zip(demand[start:], plan[start:]) if r * per_replica < d)
    return {"short_hours": short, "replica_hours": sum(plan[start:])}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--weeks", type=int, default=3)
    ap.add_argument("--per-replica", type=float, default=10)
    ap.add_argument("--lead-h", type=int, default=1)
    a = ap.parse_args()
    demand = []
    for h in range(a.weeks * WEEK):
        day, hour = divmod(h % WEEK, 24)
        demand.append(80 if day < 5 and 9 <= hour < 12 else 20)
    for name, plan in (("reactive", plan_reactive(demand, a.per_replica, a.lead_h, 0.2)),
                       ("predictive", plan_predictive(demand, a.per_replica, a.lead_h, 0.2))):
        s = score(demand, plan, a.per_replica, start=WEEK)
        print(f"{name}: short {s['short_hours']} hours, {s['replica_hours']} replica-hours")
