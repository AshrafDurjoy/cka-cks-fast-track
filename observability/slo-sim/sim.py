#!/usr/bin/env python3
"""Run a named incident through the burn-rate tiers and two plain threshold alerts, and print what each would have done.
Status: unit tested; the series are made up. Use:  python3 sim.py outage|leak|blip [--slo 0.999] [--period-days 30]   (not run)
"""

import argparse
import sys

import slo_math as sm


def _series(*parts):
    out = []
    for minutes, ratio in parts:
        out += [ratio] * minutes
    return out


def _outage(b):
    return _series((30, 0.0), (90, 1.0), (60, 0.0)), 30, "a 90 minute total outage starting at minute 30"


def _leak(b):
    return _series((60, 0.0), (720, 8 * b), (60, 0.0)), 60, "a slow leak at 8 times the sustainable error rate for 12 hours"


def _blip(b):
    return _series((60, 0.0), (2, 1.0), (60, 0.0)), 60, "a 2 minute total outage"


SCENARIOS = {"outage": _outage, "leak": _leak, "blip": _blip}


def _line(label, start, first, last, spent=None):
    if first is None:
        return f"  {label}: never fires"
    s = f"  {label}: fires at minute {first} ({first - start:+d} min from the start), clears at minute {last}"
    if spent is not None:
        s += f", budget spent when it fired {spent * 100:.1f}%"
    return s


def run(name, slo, period_days):
    if name not in SCENARIOS:
        raise ValueError(f"unknown scenario {name!r}; choose one of {', '.join(sorted(SCENARIOS))}")
    b = sm.budget(slo)
    series, start, text = SCENARIOS[name](b)
    r = sm.simulate(series, slo, period_days)
    out = [f"Scenario: {text}. SLO {slo * 100:g}% over {period_days} days (budget {sm.budget_minutes(slo, period_days):.1f} minutes of full outage).", ""]
    for t in r["tiers"]:
        out.append(_line(f"{t['severity']} {t['burn']:g}x ({t['long_h']}h and {t['short_m']}m)", start, t["first_fire_min"], t["last_fire_min"], t["budget_spent_at_fire"]))
    for label, win in (("10 minute threshold alert", 10), (f"{period_days} day threshold alert", period_days * 1440)):
        n = sm.naive_threshold(series, b, win)
        out.append(_line(label, start, n["first_fire_min"], n["last_fire_min"]))
    out.append(f"  budget spent by the whole scenario: {r['budget_spent_total'] * 100:.1f}%")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("scenario")
    ap.add_argument("--slo", type=float, default=0.999)
    ap.add_argument("--period-days", type=int, default=30)
    a = ap.parse_args()
    try:
        sys.stdout.write(run(a.scenario, a.slo, a.period_days))
    except ValueError as e:
        sys.exit(f"sim: {e}")
