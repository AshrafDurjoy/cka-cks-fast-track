#!/usr/bin/env python3
"""Error budget maths and a burn-rate alert simulator. Status: unit tested on fake series.

Burn rate = error ratio / error budget, where budget = 1 - SLO. A burn rate of 1 spends exactly the whole budget over the SLO
period. An alert tier fires when the error ratio averaged over a long window AND over a short window are both above
burn x budget: the long window says the spend is real, the short window says it is still happening.

The default tiers (14.4 over 1h and 5m, 6 over 6h and 30m, 3 over 1d and 2h, 1 over 3d and 6h) are from memory of the Google SRE
Workbook, not checked; only the 14.4 / 1h tier was seen in a search snippet. The arithmetic (budget spent = burn x window /
period) is exact.

Simulation assumptions: one sample per minute, constant traffic (so averaging ratios equals the true ratio), and a clean
history before the series starts. Real alerts also have a `for:` delay, which is ignored here.
"""

DEFAULT_TIERS = [
    {"burn": 14.4, "long_h": 1, "short_m": 5, "severity": "page"},
    {"burn": 6, "long_h": 6, "short_m": 30, "severity": "page"},
    {"burn": 3, "long_h": 24, "short_m": 120, "severity": "ticket"},
    {"burn": 1, "long_h": 72, "short_m": 360, "severity": "ticket"},
]


def budget(slo):
    if not 0 < slo < 1:
        raise ValueError("SLO must be strictly between 0 and 1, for example 0.999")
    return 1 - slo


def burn_rate(error_ratio, slo):
    return error_ratio / budget(slo)


def budget_minutes(slo, period_days):
    return budget(slo) * period_days * 24 * 60


def budget_spent(burn, window_hours, period_days):
    """Share of the whole budget spent by running at `burn` for `window_hours`."""
    return burn * window_hours / (period_days * 24)


def hours_to_exhaust(burn, period_days):
    return period_days * 24 / burn


def _check(series, slo):
    if not series:
        raise ValueError("empty series")
    if any(not 0 <= x <= 1 for x in series):
        raise ValueError("error ratios must be between 0 and 1")
    budget(slo)


def _prefix(series):
    p = [0.0]
    for x in series:
        p.append(p[-1] + x)
    return p


def _window_avg(p, i, size):
    """Average error ratio of the `size` minutes ending at index i, with a clean history before the series."""
    lo = max(0, i + 1 - size)
    return (p[i + 1] - p[lo]) / size


def _fires(p, n, long_m, short_m, threshold):
    out = []
    for i in range(n):
        if _window_avg(p, i, long_m) > threshold and _window_avg(p, i, short_m) > threshold:
            out.append(i)
    return out


def simulate(series, slo, period_days, tiers=None):
    _check(series, slo)
    b = budget(slo)
    p = _prefix(series)
    n = len(series)
    period_m = period_days * 24 * 60
    result = []
    for t in tiers or DEFAULT_TIERS:
        fire = _fires(p, n, int(t["long_h"] * 60), int(t["short_m"]), t["burn"] * b)
        first = fire[0] if fire else None
        result.append({**t, "first_fire_min": first, "last_fire_min": fire[-1] if fire else None, "fire_minutes": len(fire),
                       "budget_spent_at_fire": (p[first + 1] / (b * period_m)) if first is not None else None})
    return {"tiers": result, "budget_spent_total": p[-1] / (b * period_m)}


def naive_threshold(series, threshold, window_m):
    """The 'alert when the error ratio is above X' rule over one window, for comparison."""
    if not series:
        raise ValueError("empty series")
    p = _prefix(series)
    fire = [i for i in range(len(series)) if _window_avg(p, i, window_m) > threshold]
    return {"first_fire_min": fire[0] if fire else None, "last_fire_min": fire[-1] if fire else None, "fire_minutes": len(fire)}
