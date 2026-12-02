#!/usr/bin/env python3
"""Generate a PrometheusRule with multiwindow multi-burn-rate SLO alerts. Status: unit tested by parsing the YAML; not run
through promtool or Prometheus (neither is installed here).

Give it an SLO, the period, and two query expressions that contain the placeholder {w} where the range window goes, for example
  --errors 'sum(rate(http_requests_total{job="web",code=~"5.."}[{w}]))'
  --total  'sum(rate(http_requests_total{job="web"}[{w}]))'
It writes one recording rule per window and four alerts. An alert fires when the error ratio over the long window AND over the
short window are both above burn x budget (budget = 1 - SLO). The four tiers are from slo_math.DEFAULT_TIERS (from memory of the
Google SRE Workbook, not checked). The `for:` durations are my choice, not from a source.

Use:  python3 gen_rules.py --name demo_web --slo 0.995 --period-days 28 --errors '...' --total '...' > rule.yaml   (not run)
"""

import argparse
import re
import sys

import slo_math as sm

FOR = {"page": ["2m", "15m"], "ticket": ["1h", "1h"]}


def _win(minutes):
    if minutes % 1440 == 0:
        return f"{minutes // 1440}d"
    if minutes % 60 == 0:
        return f"{minutes // 60}h"
    return f"{minutes}m"


def generate(name, slo, period_days, errors, total, runbook="", namespace="monitoring", tiers=None):
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name or ""):
        raise ValueError("name must be lowercase letters, digits and underscores, starting with a letter")
    if period_days <= 0:
        raise ValueError("period_days must be positive")
    if "{w}" not in errors or "{w}" not in total:
        raise ValueError("--errors and --total must contain {w} where the range window goes")
    b = sm.budget(slo)
    tiers = tiers or sm.DEFAULT_TIERS
    windows = []
    for t in tiers:
        for w in (_win(int(t["short_m"])), _win(int(t["long_h"] * 60))):
            if w not in windows:
                windows.append(w)
    order = {"5m": 0, "30m": 1, "1h": 2, "2h": 3, "6h": 4, "1d": 5, "3d": 6}
    windows.sort(key=lambda w: order.get(w, 99))

    def rec(w):
        return f"slo:{name}_errors:ratio_rate{w}"

    out = ["apiVersion: monitoring.coreos.com/v1", "kind: PrometheusRule", "metadata:", f"  name: slo-{name.replace('_', '-')}",
           f"  namespace: {namespace}", "spec:", "  groups:", f"    - name: slo-{name}-recording", "      rules:"]
    for w in windows:
        expr = f"({errors.replace('{w}', w)}) / ({total.replace('{w}', w)})"
        out += [f"        - record: {rec(w)}", "          expr: |", f"            {expr}"]
    out += [f"    - name: slo-{name}-alerts", "      rules:"]
    count = {"page": 0, "ticket": 0}
    camel = "".join(p.capitalize() for p in name.split("_"))
    for t in tiers:
        lw, sw = _win(int(t["long_h"] * 60)), _win(int(t["short_m"]))
        thr = f"({t['burn']:g} * {b:g})"
        share = sm.budget_spent(t["burn"], t["long_h"], period_days) * 100
        sev = t["severity"]
        fordur = FOR[sev][min(count[sev], 1)]
        count[sev] += 1
        out += [f"        - alert: {camel}Burn{sev.capitalize()}{lw}",
                f"          expr: {rec(lw)} > {thr} and {rec(sw)} > {thr}",
                f"          for: {fordur}", "          labels:", f"            severity: {sev}", "          annotations:",
                f"            summary: \"{name} is burning its error budget {t['burn']:g}x too fast: about {share:.0f}% of the {period_days} day budget in {lw}\""]
        if runbook:
            out.append(f"            runbook: {runbook}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--name", required=True)
    ap.add_argument("--slo", type=float, required=True)
    ap.add_argument("--period-days", type=int, default=30)
    ap.add_argument("--errors", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--runbook", default="")
    ap.add_argument("--namespace", default="monitoring")
    a = ap.parse_args()
    try:
        sys.stdout.write(generate(a.name, a.slo, a.period_days, a.errors, a.total, a.runbook, a.namespace))
    except ValueError as e:
        sys.exit(f"gen_rules: {e}")
