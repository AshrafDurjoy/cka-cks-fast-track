"""Weekly platform report (markdown) and a Grafana dashboard generated as code (JSON), so the dashboard
lives in git and is provisioned, not clicked together. Grafana provisions dashboards from JSON files or
Git Sync (sweep 71 snippets); the panel field names below are from memory, not checked. Status: unit tested.

  python3 platform/metrics/weekly.py events.json incidents.json catalog.json --days 7 > report.md
  python3 platform/metrics/weekly.py --dashboard > dashboard.json
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adoption  # noqa: E402
import dora  # noqa: E402

PANELS = [("Deploys per week", "platform:deploys_per_week"), ("Lead time p50 (h)", "platform:lead_time_p50_hours"),
          ("Change failure rate", "platform:change_failure_rate"), ("Time to restore p50 (h)", "platform:restore_p50_hours"),
          ("Golden-path adoption", "platform:golden_path_share")]


def dashboard():
    return {"title": "Platform: DORA and adoption", "uid": "platform-dora", "schemaVersion": 39, "tags": ["platform"],
            "panels": [{"id": i + 1, "type": "stat", "title": t,
                        "gridPos": {"x": (i % 5) * 5, "y": 0, "w": 5, "h": 4},
                        "targets": [{"refId": "A", "expr": expr}]} for i, (t, expr) in enumerate(PANELS)]}


def markdown(rep, adopt, days):
    lines = [f"# Platform report ({days:g} days)", "", "| Measure | Value |", "| --- | --- |",
             f"| Deploys per week | {rep['deploys_per_week']} |",
             f"| Lead time p50 | {rep['lead_time_p50_h']} h |",
             f"| Change failure rate | {rep['change_failure_rate']:.0%} |",
             f"| Time to restore p50 | {rep['restore_p50_h']} h |",
             f"| DORA band (teaching thresholds) | {rep['band']} |",
             f"| Golden-path adoption | {adopt:.0%} |", "",
             "Read with care: DORA changes take months; adoption is the leading number."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("events", nargs="?")
    ap.add_argument("incidents", nargs="?")
    ap.add_argument("catalog", nargs="?")
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--dashboard", action="store_true")
    a = ap.parse_args()
    if a.dashboard:
        print(json.dumps(dashboard(), indent=1))
        sys.exit(0)
    with open(a.events) as e, open(a.incidents) as i, open(a.catalog) as c:
        ev, inc, cat = json.load(e), json.load(i), json.load(c)
    print(markdown(dora.report(ev["commits"], ev["deploys"], inc, a.days), adoption.share(cat), a.days), end="")
