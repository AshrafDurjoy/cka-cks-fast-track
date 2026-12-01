"""Baseline scheduling simulator for the bake-off: replays a trace on N nodes of 8 GPUs under two
admission policies, so real schedulers (Kueue, Volcano, KAI) have numbers to beat. Status: unit tested.

- fifo: strict arrival order with gang placement (a training job needs whole free nodes). One big job at
  the head blocks everything behind it (head-of-line blocking).
- backfill: if the head does not fit, start later jobs that fit now. Better use and shorter waits for
  small jobs, but big gangs can wait much longer (starvation).

  python3 gpu/scheduler-bakeoff/sim.py trace.json --nodes 16
"""

import argparse
import heapq
import json
import statistics

GPN = 8


def _fits(job, free):
    if job["gpus"] >= GPN:
        return sum(1 for f in free if f == GPN) >= job["gpus"] // GPN
    return any(f >= job["gpus"] for f in free)


def _place(job, free):
    taken = []
    if job["gpus"] >= GPN:
        need = job["gpus"] // GPN
        for i, f in enumerate(free):
            if f == GPN and need:
                free[i] = 0
                taken.append((i, GPN))
                need -= 1
    else:
        # best fit: the partly used node with the least room that still fits, keeps whole nodes free
        i = min((i for i, f in enumerate(free) if f >= job["gpus"]), key=lambda i: (free[i] == GPN, free[i]))
        free[i] -= job["gpus"]
        taken.append((i, job["gpus"]))
    return taken


def simulate(trace, nodes, policy="fifo"):
    free = [GPN] * nodes
    queue, running, waits, starts = [], [], {}, {}
    events = sorted(trace, key=lambda j: j["arrive"])
    i, now, busy_gpu_s = 0, 0.0, 0.0
    while i < len(events) or queue or running:
        next_arrive = events[i]["arrive"] if i < len(events) else float("inf")
        next_end = running[0][0] if running else float("inf")
        now = min(next_arrive, next_end)
        if next_end <= next_arrive:
            _, _, taken = heapq.heappop(running)
            for n, g in taken:
                free[n] += g
        else:
            queue.append(events[i])
            i += 1
        started = True
        while started and queue:
            started = False
            for k, job in enumerate(queue):
                if job["gpus"] > nodes * GPN:
                    queue.pop(k)  # can never fit
                    started = True
                    break
                if _fits(job, free):
                    taken = _place(job, free)
                    heapq.heappush(running, (now + job["duration"], job["id"], taken))
                    waits[job["id"]] = now - job["arrive"]
                    starts[job["id"]] = now
                    busy_gpu_s += job["gpus"] * job["duration"]
                    queue.pop(k)
                    started = True
                    break
                if policy == "fifo":
                    break  # strict order: nothing passes the head
    makespan = max((starts[j["id"]] + j["duration"] for j in trace if j["id"] in starts), default=0)
    big = [waits[j["id"]] for j in trace if j["gpus"] >= 32 and j["id"] in waits]
    w = sorted(waits.values())
    return {
        "policy": policy,
        "wait_p50_s": round(statistics.median(w), 1) if w else 0,
        "wait_p95_s": round(w[int(0.95 * (len(w) - 1))], 1) if w else 0,
        "utilisation": round(busy_gpu_s / (nodes * GPN * makespan), 3) if makespan else 0,
        "big_job_max_wait_s": round(max(big), 1) if big else 0,
        "jobs_run": len(waits),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--nodes", type=int, default=16)
    a = ap.parse_args()
    with open(a.trace) as f:
        tr = json.load(f)
    for p in ("fifo", "backfill"):
        print(json.dumps(simulate(tr, a.nodes, p)))
