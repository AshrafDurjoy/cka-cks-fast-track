#!/usr/bin/env python3
"""Predict which pod the scheduler preempts, which one the kubelet evicts under memory pressure, and which one the Linux OOM killer picks.
Status: unit tested on made-up nodes and pods; never compared with a real node.

Three different components can decide which container dies, and they do not use the same rules:
1. scheduler preemption, at admission: a pending higher-priority pod displaces lower-priority pods, avoiding PodDisruptionBudgets on a best-effort
   basis. preemptionPolicy: Never means the pod waits instead of preempting.
2. kubelet node-pressure eviction, at run time: pods are ranked first by whether their usage exceeds their requests, then by priority, then by
   how far over the request they are (search snippet, oneuptime, page not opened, not checked).
3. the Linux OOM killer, inside the kernel: it kills the process with the highest oom_score, which Kubernetes biases with oom_score_adj. It
   ignores priority. From memory (not checked): -997 for Guaranteed and critical pods, 1000 for BestEffort, and for Burstable
   min(max(2, 1000 - (1000 * memory_request) // node_memory), 999).

Input JSON: {"node": {"cpu": cores, "memory": bytes}, "pods": [pod...], "pending": pod}; a pod is {name, priority, requests {cpu, memory},
limits {cpu, memory}, usage {memory}, pdb_protected, preemption_policy}.

Use:  python3 who_dies.py scenario.json      (not run)
"""

import json
import sys

CRITICAL_PRIORITY = 2_000_000_000


def qos(requests, limits):
    requests, limits = requests or {}, limits or {}
    if not requests and not limits:
        return "BestEffort"
    eff = {k: requests.get(k, limits.get(k)) for k in ("cpu", "memory")}
    if all(eff[k] is not None and limits.get(k) == eff[k] for k in ("cpu", "memory")):
        return "Guaranteed"
    return "Burstable"


def oom_score_adj(pod, node_memory):
    if pod.get("priority", 0) >= CRITICAL_PRIORITY:
        return -997
    q = qos(pod.get("requests"), pod.get("limits"))
    if q == "Guaranteed":
        return -997
    if q == "BestEffort":
        return 1000
    req = (pod.get("requests") or {}).get("memory", 0) or 0
    return min(max(2, 1000 - (1000 * int(req)) // int(node_memory)), 999)


def oom_order(pods, node):
    return sorted(pods, key=lambda p: -oom_score_adj(p, node["memory"]))


def eviction_order(pods):
    def key(p):
        req = (p.get("requests") or {}).get("memory", 0) or 0
        use = (p.get("usage") or {}).get("memory", 0) or 0
        over = use > req
        return (0 if over else 1, p.get("priority", 0), -(use - req))
    return sorted(pods, key=key)


def _fits(free, need):
    return free["cpu"] >= need.get("cpu", 0) - 1e-9 and free["memory"] >= need.get("memory", 0) - 1e-9


def preemption(pending, pods, node):
    used = {k: sum((p.get("requests") or {}).get(k, 0) for p in pods) for k in ("cpu", "memory")}
    free = {k: node[k] - used[k] for k in ("cpu", "memory")}
    need = pending.get("requests") or {}
    out = {"fits_without": False, "possible": False, "victims": [], "pdb_violations": [], "note": ""}
    if _fits(free, need):
        out.update(fits_without=True, possible=True)
        return out
    if pending.get("preemption_policy") == "Never":
        out["note"] = "preemptionPolicy: Never, so the pod waits for room instead of preempting"
        return out
    cands = sorted((p for p in pods if p.get("priority", 0) < pending.get("priority", 0)),
                   key=lambda p: (bool(p.get("pdb_protected")), p.get("priority", 0), p["name"]))
    chosen, f = [], dict(free)
    for p in cands:
        if _fits(f, need):
            break
        chosen.append(p)
        for k in ("cpu", "memory"):
            f[k] += (p.get("requests") or {}).get(k, 0)
    if not _fits(f, need):
        out["note"] = "not enough room even if every lower-priority pod were removed"
        return out
    for p in sorted(chosen, key=lambda p: (-p.get("priority", 0), p["name"])):      # reprieve: try to keep the highest-priority victims
        trial = dict(f)
        for k in ("cpu", "memory"):
            trial[k] -= (p.get("requests") or {}).get(k, 0)
        if _fits(trial, need):
            chosen.remove(p)
            f = trial
    out.update(possible=True, victims=[{"name": p["name"], "priority": p.get("priority", 0)} for p in chosen],
               pdb_violations=[p["name"] for p in chosen if p.get("pdb_protected")])
    return out


def load(text):
    try:
        d = json.loads(text)
    except ValueError:
        raise ValueError("not JSON")
    if not isinstance(d, dict) or not isinstance(d.get("node"), dict) or not isinstance(d.get("pods"), list):
        raise ValueError("expected an object with node and pods")
    n = d["node"]
    if not all(isinstance(n.get(k), (int, float)) and n[k] > 0 for k in ("cpu", "memory")):
        raise ValueError("node needs positive cpu (cores) and memory (bytes)")
    for p in d["pods"] + ([d["pending"]] if isinstance(d.get("pending"), dict) else []):
        if not isinstance(p, dict) or "name" not in p:
            raise ValueError("every pod needs a name")
    return d


def _gi(b):
    return f"{b / 1024 ** 3:.1f} GiB"


def report(d):
    node, pods = d["node"], d["pods"]
    out = []
    if isinstance(d.get("pending"), dict):
        r = preemption(d["pending"], pods, node)
        out.append(f"1. scheduler preemption for pending pod {d['pending']['name']} (priority {d['pending'].get('priority', 0)}):")
        if r["fits_without"]:
            out.append("   it fits without removing anything.")
        elif r["victims"]:
            out.append("   victims: " + ", ".join(f"{v['name']} (priority {v['priority']})" for v in r["victims"]))
            if r["pdb_violations"]:
                out.append("   WARNING: " + ", ".join(r["pdb_violations"]) + " is protected by a PodDisruptionBudget and would be broken.")
        else:
            out.append("   no victims: " + (r["note"] or "none needed"))
    out.append("2. kubelet eviction order under memory pressure (first is evicted first):")
    for i, p in enumerate(eviction_order(pods), 1):
        req = (p.get("requests") or {}).get("memory", 0) or 0
        use = (p.get("usage") or {}).get("memory", 0) or 0
        out.append(f"   {i}. {p['name']}: priority {p.get('priority', 0)}, using {_gi(use)} against a request of {_gi(req)}" + (" (over its request)" if use > req else ""))
    out.append("3. Linux OOM killer order (highest oom_score_adj dies first):")
    for i, p in enumerate(oom_order(pods, node), 1):
        out.append(f"   {i}. {p['name']}: oom_score_adj {oom_score_adj(p, node['memory'])} ({qos(p.get('requests'), p.get('limits'))}, priority {p.get('priority', 0)})")
    out.append("The Linux OOM killer ignores priority: a high-priority pod with a small memory request can die before a low-priority pod with a large one. "
               "Give important pods a memory request equal to their limit (Guaranteed) so the kernel protects them.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: who_dies.py scenario.json")
    try:
        sys.stdout.write(report(load(open(sys.argv[1]).read())))
    except (ValueError, OSError) as e:
        sys.exit(f"who_dies: {e}")
