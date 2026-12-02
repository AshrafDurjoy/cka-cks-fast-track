"""Seeded workload trace for the scheduler bake-off: gang training jobs (whole 8-GPU nodes) and 1-GPU
inference pods, with priorities and teams. Status: unit tested.

  python3 gpu/scheduler-bakeoff/trace.py --jobs 500 --seed 1 > trace.json
"""

import argparse
import json
import random


def make(jobs=500, seed=0, train_share=0.3, mean_gap_s=60):
    rnd = random.Random(seed)
    t, out = 0.0, []
    for i in range(jobs):
        t += rnd.expovariate(1 / mean_gap_s)
        if rnd.random() < train_share:
            gpus = 8 * rnd.choice([1, 1, 2, 4, 8])
            dur = rnd.uniform(1800, 4 * 3600)
            kind, prio = "train", rnd.choice([1, 2])
        else:
            gpus, dur, kind, prio = 1, rnd.uniform(300, 1800), "infer", 3
        out.append({"id": f"j{i}", "arrive": round(t, 1), "gpus": gpus, "duration": round(dur, 1),
                    "kind": kind, "priority": prio, "team": rnd.choice(["research", "search", "ads"])})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=500)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    print(json.dumps(make(a.jobs, a.seed)))
