#!/usr/bin/env python3
"""A small simulator of the Horizontal Pod Autoscaler algorithm, to see flapping and what a stabilization window costs. Status: unit tested on made-up load;
never compared with a real HPA.

Algorithm (the formula is from a search snippet, meteorops, page not opened): every sync period (15 s) the HPA computes
desired = ceil(current * metric / target), keeps it within min and max, and does nothing when the metric is within a tolerance of the target.
From memory, NOT checked: the tolerance is 10%; the scale-down stabilization window defaults to 300 s and the scale-up window to 0; scale-up uses the
minimum of the recommendations in its window and scale-down the maximum; the default policies allow scale-up by 4 pods or 100% per 15 s (selectPolicy
Max) and scale-down by 100% per 15 s; the metric is the average utilisation of the pods against their CPU requests.

Model limits: replicas serve load at once (no start-up time, no readiness delay), the metric is exact (no noise, no metrics-server lag), and demand is
a function of time in CPU cores. So it shows the controller's logic, not a real cluster's timing.

Use:  python3 hpa_sim.py oscillate|step|ramp [--down-window 300] [--request-cores 0.5] [--target 60]      (not run)
"""

import argparse
import math
import sys

SYNC_S = 15
DEFAULT_UP = [("pods", 4, 15), ("percent", 100, 15)]
DEFAULT_DOWN = [("percent", 100, 15)]


def desired_replicas(current, util, target, min_r, max_r, tolerance=0.1):
    ratio = util / target
    desired = current if abs(1 - ratio) <= tolerance else math.ceil(current * ratio - 1e-9)
    return max(min_r, min(max_r, desired))


def _remaining(policies, select, events, now, current, direction):
    """How many replicas the policies still allow to change in this step."""
    if select == "Disabled":
        return 0
    allowed = []
    for kind, value, period in policies:
        used = sum(abs(d) for t, d in events if t > now - period and (d > 0) == (direction == "up"))
        base = current - used if direction == "up" else current + used
        limit = value if kind == "pods" else math.ceil(base * value / 100 - 1e-9)
        allowed.append(max(0, limit - used))
    if not allowed:
        return 0
    return min(allowed) if select == "Min" else max(allowed)


def flaps(series):
    last, count = 0, 0
    for a, b in zip(series, series[1:]):
        d = (b > a) - (b < a)
        if d and last and d != last:
            count += 1
        if d:
            last = d
    return count


def simulate(demand, seconds, request_cores, target_util, min_replicas, max_replicas, start_replicas, scale_down_window=300, scale_up_window=0,
             scale_up_policies=None, scale_down_policies=None, scale_up_select="Max", scale_down_select="Max", tolerance=0.1):
    if request_cores <= 0:
        raise ValueError("the HPA needs a CPU request on the pods (request_cores must be positive)")
    if target_util <= 0 or min_replicas < 1 or max_replicas < 1 or start_replicas < 1 or min_replicas > max_replicas:
        raise ValueError("target_util, min, max and start replicas must be positive and min must not exceed max")
    up_pol, down_pol = scale_up_policies or DEFAULT_UP, scale_down_policies or DEFAULT_DOWN
    cur = max(min_replicas, min(max_replicas, start_replicas))
    recs, events, times, series = [], [], [], []
    for t in range(0, seconds, SYNC_S):
        util = demand(t) / (cur * request_cores) * 100
        d = desired_replicas(cur, util, target_util, min_replicas, max_replicas, tolerance)
        recs.append((t, d))
        up_rec = min(r for rt, r in recs if rt >= t - scale_up_window)
        down_rec = max(r for rt, r in recs if rt >= t - scale_down_window)
        new = cur
        if cur < up_rec:
            new = min(up_rec, cur + _remaining(up_pol, scale_up_select, events, t, cur, "up"))
        elif cur > down_rec:
            new = max(down_rec, cur - _remaining(down_pol, scale_down_select, events, t, cur, "down"))
        if new != cur:
            events.append((t, new - cur))
        cur = new
        times.append(t)
        series.append(cur)
        recs = [x for x in recs if x[0] >= t - max(scale_down_window, scale_up_window, 1)]

    def at(time_s):
        best = series[0]
        for ts, v in zip(times, series):
            if ts <= time_s:
                best = v
        return best

    def first_time_at(n):
        return next((ts for ts, v in zip(times, series) if v == n), None)

    return {"times": times, "replicas": series, "at": at, "first_time_at": first_time_at, "flaps": flaps(series),
            "replica_seconds": sum(series) * SYNC_S, "events": len(events)}


SCENARIOS = {
    "oscillate": lambda t: 2.4 if (t // 60) % 2 == 0 else 1.0,
    "step": lambda t: 2.4 if t < 300 else 0.6,
    "ramp": lambda t: 0.5 + min(t, 1200) / 1200 * 3.0,
}


def report(demand, seconds, request_cores=0.5, target_util=60, min_replicas=1, max_replicas=20, start_replicas=2):
    rows, results = [], {}
    for w in (0, 120, 300):
        r = simulate(demand, seconds, request_cores, target_util, min_replicas, max_replicas, start_replicas, scale_down_window=w)
        results[w] = r
        rows.append(f"scale-down window {w} s: {r['events']} scale events, {r['flaps']} flaps, min {min(r['replicas'])} max {max(r['replicas'])} replicas, "
                    f"{r['replica_seconds'] / 3600:.1f} replica-hours")
    out = [f"{seconds} s of load, target {target_util}% of a {request_cores} core request, replicas {min_replicas} to {max_replicas}:"] + rows
    if results[0]["flaps"] >= 4 and results[300]["flaps"] < results[0]["flaps"]:
        extra = (results[300]["replica_seconds"] - results[0]["replica_seconds"]) / 3600
        out.append(f"Flapping with no scale-down window. A 300 s window cuts the flaps from {results[0]['flaps']} to {results[300]['flaps']} and costs "
                   f"{extra:.1f} extra replica-hours here: that is the trade. Keep scale-up fast and scale-down slow.")
    else:
        out.append("No flapping to fix in this load.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("scenario", choices=sorted(SCENARIOS))
    ap.add_argument("--seconds", type=int, default=1800)
    ap.add_argument("--request-cores", type=float, default=0.5)
    ap.add_argument("--target", type=float, default=60)
    ap.add_argument("--max", type=int, default=20)
    a = ap.parse_args()
    try:
        sys.stdout.write(report(SCENARIOS[a.scenario], a.seconds, a.request_cores, a.target, 1, a.max, 2))
    except ValueError as e:
        sys.exit(f"hpa_sim: {e}")
