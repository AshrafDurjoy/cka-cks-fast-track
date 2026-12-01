"""Pod health and GPU capacity report from kubectl JSON.

Usage (Status: not run):
  kubectl --context kind-cka get pods -A -o json | python3 -m tools.python.podhealth pods --min-restarts 3
  python3 -m tools.python.podhealth gpus --nodes nodes.json --pods pods.json

Reads JSON so it needs no Kubernetes client library. Plan days 4, 6, 8-10.
"""

import argparse
import json
import sys

GPU = "nvidia.com/gpu"
DONE_PHASES = {"Succeeded", "Failed"}


def unhealthy_pods(data, min_restarts=3):
    """Return pods that are not ready, waiting with a reason, pending, or restarting a lot."""
    out = []
    for p in data.get("items", []):
        status = p.get("status", {})
        phase = status.get("phase", "Unknown")
        if phase == "Succeeded":
            continue
        reasons = []
        if phase not in ("Running",):
            reasons.append(f"phase {phase}")
        for c in status.get("containerStatuses", []) or []:
            if not c.get("ready", False) and phase == "Running":
                reasons.append("not ready")
            waiting = (c.get("state") or {}).get("waiting")
            if waiting and waiting.get("reason"):
                reasons.append(waiting["reason"])
            restarts = c.get("restartCount", 0)
            if restarts >= min_restarts:
                reasons.append(f"{restarts} restarts")
        if reasons:
            meta = p.get("metadata", {})
            out.append({
                "namespace": meta.get("namespace", ""),
                "name": meta.get("name", ""),
                "node": p.get("spec", {}).get("nodeName", ""),
                "reasons": sorted(set(reasons)),
            })
    return out


def _gpu_limit(pod):
    total = 0
    for c in pod.get("spec", {}).get("containers", []):
        total += int((c.get("resources", {}).get("limits", {}) or {}).get(GPU, 0))
    return total


def gpu_capacity(nodes, pods):
    """GPUs allocatable, requested by live pods, and free, per GPU node."""
    used = {}
    for p in pods.get("items", []):
        if p.get("status", {}).get("phase") in DONE_PHASES:
            continue
        node = p.get("spec", {}).get("nodeName")
        if node:
            used[node] = used.get(node, 0) + _gpu_limit(p)
    rows = []
    for n in nodes.get("items", []):
        alloc = int(n.get("status", {}).get("allocatable", {}).get(GPU, 0))
        if alloc == 0:
            continue
        name = n["metadata"]["name"]
        req = used.get(name, 0)
        rows.append({"node": name, "allocatable": alloc, "requested": req, "free": alloc - req})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("pods")
    p1.add_argument("--min-restarts", type=int, default=3)
    p2 = sub.add_parser("gpus")
    p2.add_argument("--nodes", required=True)
    p2.add_argument("--pods", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "pods":
        rows = unhealthy_pods(json.load(sys.stdin), args.min_restarts)
        for r in rows:
            print(f'{r["namespace"]}/{r["name"]}\t{r["node"]}\t{", ".join(r["reasons"])}')
        return 1 if rows else 0
    with open(args.nodes) as fn, open(args.pods) as fp:
        for r in gpu_capacity(json.load(fn), json.load(fp)):
            print(f'{r["node"]}\t{r["requested"]}/{r["allocatable"]} used\t{r["free"]} free')
    return 0


if __name__ == "__main__":
    sys.exit(main())
