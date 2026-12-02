"""The four DORA keys from plain event files. Status: unit tested.

Inputs: commits [{sha, time}] in commit order, deploys [{sha, time, service}] where sha is the newest
commit shipped, incidents [{start, end, deploy_sha}] linked to the deploy that caused them. Times are
seconds. A deploy ships every commit since the previous deploy of the same service (one service per file
here). Band thresholds are a teaching summary of the DORA report's clusters, not checked.

  python3 platform/metrics/dora.py commits.json deploys.json incidents.json --days 28
"""

import argparse
import json
import statistics


def deploy_frequency(deploys, days):
    return len(deploys) / (days / 7)


def lead_time_p50_s(commits, deploys):
    order = {c["sha"]: i for i, c in enumerate(commits)}
    times = [c["time"] for c in commits]
    waits, shipped = [], -1
    for d in sorted(deploys, key=lambda d: d["time"]):
        idx = order.get(d["sha"])
        if idx is None or idx <= shipped:
            continue
        waits.extend(d["time"] - t for t in times[shipped + 1: idx + 1])
        shipped = idx
    return statistics.median(waits) if waits else None


def change_failure_rate(deploys, incidents):
    if not deploys:
        return 0.0
    bad = {i["deploy_sha"] for i in incidents}
    return sum(1 for d in deploys if d["sha"] in bad) / len(deploys)


def time_to_restore_p50_s(incidents):
    return statistics.median(i["end"] - i["start"] for i in incidents) if incidents else None


def band(per_week, lead_h, cfr, restore_h):
    if per_week >= 7 and (lead_h or 0) < 24 and cfr <= 0.15 and (restore_h or 0) < 1:
        return "elite"
    if per_week >= 1 and (lead_h or 0) < 24 * 7 and cfr <= 0.2 and (restore_h or 0) < 24:
        return "high"
    if per_week >= 1 / 4.3 and cfr <= 0.3:
        return "medium"
    return "low"


def report(commits, deploys, incidents, days):
    pw = deploy_frequency(deploys, days)
    lt = lead_time_p50_s(commits, deploys)
    cfr = change_failure_rate(deploys, incidents)
    rt = time_to_restore_p50_s(incidents)
    lead_h = None if lt is None else round(lt / 3600, 2)
    restore_h = None if rt is None else round(rt / 3600, 2)
    return {"deploys_per_week": round(pw, 2), "lead_time_p50_h": lead_h, "change_failure_rate": round(cfr, 3),
            "restore_p50_h": restore_h, "band": band(pw, lead_h, cfr, restore_h)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("commits")
    ap.add_argument("deploys")
    ap.add_argument("incidents")
    ap.add_argument("--days", type=float, default=28)
    a = ap.parse_args()
    with open(a.commits) as c, open(a.deploys) as d, open(a.incidents) as i:
        print(json.dumps(report(json.load(c), json.load(d), json.load(i), a.days)))
