"""Measure a bake-off arm from the cluster: wait per job = first pod's PodScheduled time minus the Job's
creation time, then the same summary shape as sim.py. Input is `kubectl get pods -n bakeoff -o json`.
Status: unit tested on fixture JSON.

  kubectl -n bakeoff get pods -o json | python3 gpu/scheduler-bakeoff/metrics.py
"""

import datetime as dt
import json
import statistics
import sys

FMT = "%Y-%m-%dT%H:%M:%SZ"


def _t(s):
    return dt.datetime.strptime(s, FMT)


def waits(pods_json):
    first = {}
    for p in pods_json.get("items", []):
        job = p["metadata"].get("labels", {}).get("bakeoff/job")
        if not job:
            continue
        created = _t(p["metadata"]["creationTimestamp"])
        sched = next((c for c in p.get("status", {}).get("conditions", [])
                      if c["type"] == "PodScheduled" and c["status"] == "True"), None)
        if sched is None:
            first.setdefault(job, (created, None))
            continue
        w = (_t(sched["lastTransitionTime"]) - created).total_seconds()
        prev = first.get(job)
        if prev is None or prev[1] is None or w < prev[1]:
            first[job] = (created, w)
    return {j: w for j, (_, w) in first.items()}


def summary(pods_json, arm):
    w = waits(pods_json)
    done = sorted(x for x in w.values() if x is not None)
    return {"arm": arm, "jobs": len(w), "scheduled": len(done), "never_scheduled": len(w) - len(done),
            "wait_p50_s": statistics.median(done) if done else None,
            "wait_p95_s": done[int(0.95 * (len(done) - 1))] if done else None}


if __name__ == "__main__":
    arm = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    print(json.dumps(summary(json.load(sys.stdin), arm)))
