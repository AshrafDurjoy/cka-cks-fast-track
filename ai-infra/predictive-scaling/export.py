"""Turn the next 24 hours of planned replicas into KEDA cron triggers that start one lead time early.
Status: unit tested.

CHECKED (KEDA v2.21 cron scaler docs, opened sweep 58): cron triggers take timezone, start, end and
desiredReplicas (a string); start and end must differ; desiredReplicas acts as a moving minimum because
the HPA takes the max of all metrics, so a queue trigger still scales above it; scale to zero off-hours
with minReplicaCount 0, never desiredReplicas 0.

  python3 ai-infra/predictive-scaling/export.py --lead-min 10 --baseline 2 < plan24.json
"""

import argparse
import json
import sys


def windows(plan, baseline):
    """Group consecutive hours with the same replicas above baseline: [(start_h, end_h, replicas)]."""
    out, start, cur = [], None, None
    for h, r in enumerate(list(plan) + [baseline]):
        r = r if r > baseline else None
        if r != cur:
            if cur is not None:
                out.append((start, h, cur))
            start, cur = h, r
    return out


def _cron(minute_of_day):
    m = minute_of_day % 1440
    return f"{m % 60} {m // 60} * * *"


def triggers(plan, baseline, lead_min, timezone="Europe/London"):
    trig = []
    for start_h, end_h, reps in windows(plan, baseline):
        trig.append({"type": "cron", "metadata": {
            "timezone": timezone,
            "start": _cron(start_h * 60 - lead_min),
            "end": _cron(end_h * 60),
            "desiredReplicas": str(reps)}})
    return trig


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lead-min", type=int, default=10)
    ap.add_argument("--baseline", type=int, default=1)
    ap.add_argument("--timezone", default="Europe/London")
    a = ap.parse_args()
    print(json.dumps(triggers(json.load(sys.stdin), a.baseline, a.lead_min, a.timezone), indent=1))
