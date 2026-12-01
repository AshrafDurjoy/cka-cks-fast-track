"""GPU buying mix: how many GPUs to commit to, and what the rest should run on. Status: unit tested.

Model (textbook, not a vendor quote): you pay committed GPUs every hour whether used or not; demand
above the commitment runs on on-demand, or on spot for the share of work that is checkpointed and can
be interrupted. A committed GPU beats on-demand when it is busy more than committed/on_demand of the
hours, so the best commitment sits near the (1 - break_even) quantile of hourly demand (the classic
newsvendor answer). Prices in the examples are made up; use your own price sheet.

  python3 gpu/cost/commit.py demand.json --committed 1.5 --on-demand 4.0 --spot 1.2 --spot-share 0.3
"""

import argparse
import json
import math


def break_even_utilisation(committed_rate, on_demand_rate):
    return committed_rate / on_demand_rate


def cost(demand, commit, prices, spot_share=0.0):
    overflow_rate = spot_share * prices["spot"] + (1 - spot_share) * prices["on_demand"]
    over = sum(max(0, d - commit) for d in demand)
    idle = sum(max(0, commit - d) for d in demand)
    committed = commit * len(demand) * prices["committed"]
    return {"commit": commit, "committed": committed, "overflow": over * overflow_rate,
            "total": committed + over * overflow_rate, "idle_committed_gpu_h": idle}


def best_commit(demand, prices, spot_share=0.0, levels=None):
    levels = levels if levels is not None else range(0, max(demand) + 1)
    return min((cost(demand, k, prices, spot_share) for k in levels), key=lambda r: (r["total"], r["commit"]))


def quantile_rule(demand, prices, spot_share=0.0):
    overflow_rate = spot_share * prices["spot"] + (1 - spot_share) * prices["on_demand"]
    if prices["committed"] >= overflow_rate:
        return 0
    q = 1 - prices["committed"] / overflow_rate
    s = sorted(demand)
    return s[min(len(s) - 1, max(0, math.ceil(q * len(s)) - 1))]


def sensitivity(demand, prices, drops=(0.0, 0.2, 0.4), spot_share=0.0):
    """If on-demand prices fall by each fraction after you commit, how much more do you pay than if you had known?"""
    chosen = best_commit(demand, prices, spot_share)["commit"]
    rows = []
    for d in drops:
        p = dict(prices, on_demand=prices["on_demand"] * (1 - d))
        kept = cost(demand, chosen, p, spot_share)["total"]
        ideal = best_commit(demand, p, spot_share)
        rows.append({"on_demand_drop": d, "kept_commit": chosen, "ideal_commit": ideal["commit"],
                     "regret": round(kept - ideal["total"], 2)})
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("demand", help="JSON list of GPUs needed per hour")
    ap.add_argument("--committed", type=float, required=True)
    ap.add_argument("--on-demand", type=float, required=True)
    ap.add_argument("--spot", type=float, required=True)
    ap.add_argument("--spot-share", type=float, default=0.0)
    a = ap.parse_args()
    with open(a.demand) as f:
        dem = json.load(f)
    pr = {"committed": a.committed, "on_demand": a.on_demand, "spot": a.spot}
    b = best_commit(dem, pr, a.spot_share)
    print(f"break-even utilisation {break_even_utilisation(a.committed, a.on_demand):.0%}; "
          f"commit {b['commit']} GPUs, total {b['total']:.0f}, idle committed {b['idle_committed_gpu_h']} GPU h")
    for row in sensitivity(dem, pr, spot_share=a.spot_share):
        print(f"if on-demand drops {row['on_demand_drop']:.0%}: regret {row['regret']:.0f} "
              f"(ideal commit {row['ideal_commit']})")
