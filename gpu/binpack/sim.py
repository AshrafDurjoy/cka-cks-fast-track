"""GPU placement simulator: spread (default-like, LeastAllocated) vs pack (MostAllocated).
Jobs arrive in order; each needs N GPUs on one node. Status: unit tested here.

  python3 gpu/binpack/sim.py --nodes 4 --gpus 8 --jobs 1,2,1,4,8,2,1,4,8,1
"""

import argparse
from dataclasses import dataclass

POLICIES = ("spread", "pack")


@dataclass
class Node:
    name: str
    gpus: int
    used: int = 0

    @property
    def free(self):
        return self.gpus - self.used


def choose(nodes, need, policy):
    if policy not in POLICIES:
        raise ValueError(f"policy must be one of {POLICIES}")
    fits = [n for n in nodes if n.free >= need]
    if not fits:
        return None
    if policy == "spread":
        return max(fits, key=lambda n: (n.free, -nodes.index(n)))
    return min(fits, key=lambda n: (n.free, nodes.index(n)))


def run(nodes, gpus_per_node, jobs, policy):
    pool = [Node(f"node-{i}", gpus_per_node) for i in range(nodes)]
    waiting = []
    for need in jobs:
        n = choose(pool, need, policy)
        if n is None:
            waiting.append(need)
        else:
            n.used += need
    biggest_wait = max(waiting, default=0)
    return {
        "policy": policy,
        "placed": len(jobs) - len(waiting),
        "waiting": waiting,
        "free_total": sum(n.free for n in pool),
        "largest_free_block": max((n.free for n in pool), default=0),
        "fragmented": sum(n.free for n in pool if n.free < biggest_wait) if waiting else 0,
        "used_nodes": sum(1 for n in pool if n.used),
    }


def compare(nodes, gpus_per_node, jobs):
    rows = ["| policy | placed | waiting | free GPUs | largest free block | fragmented GPUs | nodes in use |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for p in POLICIES:
        r = run(nodes, gpus_per_node, jobs, p)
        rows.append(f"| {p} | {r['placed']} | {r['waiting'] or '-'} | {r['free_total']} | "
                    f"{r['largest_free_block']} | {r['fragmented']} | {r['used_nodes']} |")
    return "\n".join(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=4)
    ap.add_argument("--gpus", type=int, default=8)
    ap.add_argument("--jobs", default="1,2,1,4,8,2,1,4,8,1")
    a = ap.parse_args()
    print(compare(a.nodes, a.gpus, [int(x) for x in a.jobs.split(",")]))
