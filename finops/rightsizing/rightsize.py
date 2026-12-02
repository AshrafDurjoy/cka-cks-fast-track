#!/usr/bin/env python3
"""Turn observed container usage into request and limit recommendations, with risks and savings. Status: unit tested on made-up usage;
never run on real metrics.

Input: a JSON list, one object per container, with the usage percentiles you export from your metrics (for example the
container_cpu_usage_seconds_total rate and the container working set, as in linux/deep/07-memory-accounting):
  namespace, workload, container, replicas, window_days, oom_kills,
  cpu {p50, p95, p99, max} in cores, memory {p50, p95, max} in bytes, requests {cpu, memory}, limits {cpu, memory}.

Policy (from search snippets, pages not opened, so not checked): requests follow normal use with headroom (zesty.co: p50 to p75; this tool
uses p95 plus 10% because the input has no p75, which is the cautious reading); limits are the peak ceiling; leave the CPU limit off for
latency-sensitive services, or well above the request, to avoid CFS throttling; give memory a limit equal to its request so an OOM kill is
predictable (meteorops). Memory cannot be compressed, so it follows the observed MAXIMUM plus 20%, not a percentile. If the container was
OOM killed at its limit, the maximum understates the real need, so the recommendation starts from the limit it hit.

The output is a starting point. It does not know about startup spikes outside the window, batch peaks at month end, or a recent code change.

Use:  python3 rightsize.py usage.json [--node-cpu 4 --node-memory-gib 16 --price-cpu-hour 0.03 --price-gib-hour 0.004]      (not run)
"""

import argparse
import json
import math
import sys

MI = 1024 ** 2
GI = 1024 ** 3
MIN_CPU = 0.01          # 10m
MIN_MEM = 32 * MI
HOURS_PER_MONTH = 730


def qos(requests, limits):
    requests, limits = requests or {}, limits or {}
    if not requests and not limits:
        return "BestEffort"
    eff = {k: requests.get(k, limits.get(k)) for k in ("cpu", "memory")}
    if all(eff[k] is not None and limits.get(k) == eff[k] for k in ("cpu", "memory")):
        return "Guaranteed"
    return "Burstable"


def _up(x, step):
    return math.ceil(x / step - 1e-9) * step


def recommend(c, cpu_basis="p95", cpu_headroom=1.1, mem_headroom=1.2, cpu_limit="none", cpu_limit_factor=2):
    cpu, mem = c["cpu"], c["memory"]
    req, lim = c.get("requests") or {}, c.get("limits") or {}
    findings = []
    cpu_req = max(MIN_CPU, _up(cpu[cpu_basis] * cpu_headroom, 0.01))
    oom_hit = c.get("oom_kills", 0) > 0 and lim.get("memory") and mem["max"] >= 0.95 * lim["memory"]
    mem_basis = max(mem["max"], lim.get("memory", 0)) * (1.25 / 1.2) if oom_hit else mem["max"]
    mem_req = max(MIN_MEM, _up(mem_basis * mem_headroom, 8 * MI))
    if oom_hit:
        findings.append(f"the container was OOM killed {c['oom_kills']} time(s) at its limit, so the observed maximum understates the real need: "
                        "the recommendation starts from the limit it hit; raise it, then measure again")
    cpu_lim = None
    if cpu_limit == "multiple":
        cpu_lim = _up(max(cpu["max"], cpu_req) * cpu_limit_factor, 0.01)
    waste = (req["cpu"] / cpu["p95"]) if req.get("cpu") and cpu["p95"] > 0 else None
    mem_ratio = (req["memory"] / mem["max"]) if req.get("memory") and mem["max"] > 0 else None
    if waste and waste > 3:
        findings.append(f"CPU request {req['cpu'] * 1000:.0f}m is {waste:.0f} times the p95 use: over-provisioned")
    if mem_ratio and mem_ratio > 3:
        findings.append(f"memory request {req['memory'] / MI:.0f} Mi is {mem_ratio:.0f} times the observed maximum: over-provisioned")
    if lim.get("memory") and lim["memory"] < mem["max"] * 1.1 and not oom_hit:
        findings.append(f"memory limit {lim['memory'] / MI:.0f} Mi is less than 10% above the observed maximum {mem['max'] / MI:.0f} Mi: OOM risk")
    if lim.get("cpu") and lim["cpu"] < cpu["p99"]:
        findings.append(f"CPU limit {lim['cpu'] * 1000:.0f}m is below the p99 use {cpu['p99'] * 1000:.0f}m: throttling risk")
    if cpu["p95"] > 0 and cpu["p99"] >= 5 * cpu["p95"]:
        findings.append("CPU use is spiky (p99 at least 5 times p95): a request from p95 may throttle during bursts; consider a higher limit or no limit")
    confidence = "low" if c.get("window_days", 0) < 7 else "ok"
    if confidence == "low":
        findings.append(f"only {c.get('window_days', 0)} day(s) of data: low confidence, collect at least a week and include a busy period")
    return {"namespace": c["namespace"], "workload": c["workload"], "container": c["container"], "replicas": c.get("replicas", 1),
            "cpu_request": cpu_req, "cpu_request_m": int(round(cpu_req * 1000)), "cpu_limit": cpu_lim,
            "memory_request": mem_req, "memory_request_mi": int(mem_req // MI), "memory_limit": mem_req,
            "cpu_waste_ratio": waste, "memory_ratio": mem_ratio, "confidence": confidence, "findings": findings,
            "qos_now": qos(req, lim), "current": {"cpu": req.get("cpu", 0), "memory": req.get("memory", 0)}}


def fleet(containers, node_cpu=None, node_memory=None, price_cpu_hour=None, price_gib_hour=None, **policy):
    recs = [recommend(c, **policy) for c in containers]
    cur_cpu = sum(r["replicas"] * r["current"]["cpu"] for r in recs)
    cur_mem = sum(r["replicas"] * r["current"]["memory"] for r in recs)
    new_cpu = sum(r["replicas"] * r["cpu_request"] for r in recs)
    new_mem = sum(r["replicas"] * r["memory_request"] for r in recs)
    out = {"recommendations": recs, "current_cpu": cur_cpu, "current_memory": cur_mem, "recommended_cpu": new_cpu, "recommended_memory": new_mem,
           "freed_cpu": cur_cpu - new_cpu, "freed_memory": cur_mem - new_mem, "nodes_freed": None, "monthly_saving": None}
    if node_cpu and node_memory:
        before = math.ceil(max(cur_cpu / node_cpu, cur_mem / node_memory) - 1e-9)
        after = math.ceil(max(new_cpu / node_cpu, new_mem / node_memory) - 1e-9)
        out["nodes_freed"] = max(0, before - after)
    if price_cpu_hour is not None and price_gib_hour is not None:
        out["monthly_saving"] = (out["freed_cpu"] * price_cpu_hour + out["freed_memory"] / GI * price_gib_hour) * HOURS_PER_MONTH
    return out


def _nums(d, keys, name):
    if not isinstance(d, dict) or any(not isinstance(d.get(k), (int, float)) or d[k] < 0 for k in keys):
        raise ValueError(f"{name} needs non-negative numbers for {', '.join(keys)}")
    vals = [d[k] for k in keys]
    if vals != sorted(vals):
        raise ValueError(f"{name} percentiles must not decrease ({', '.join(keys)})")


def load(text):
    try:
        data = json.loads(text)
    except ValueError:
        raise ValueError("not JSON")
    if not isinstance(data, list):
        raise ValueError("expected a JSON list of container objects")
    for c in data:
        if not isinstance(c, dict) or not all(k in c for k in ("namespace", "workload", "container", "cpu", "memory", "requests", "limits")):
            raise ValueError("each container needs namespace, workload, container, cpu, memory, requests and limits")
        _nums(c["cpu"], ("p50", "p95", "p99", "max"), "cpu")
        _nums(c["memory"], ("p50", "p95", "max"), "memory")
    return data


def report(containers, **kw):
    f = fleet(containers, **kw)
    out = []
    for r in f["recommendations"]:
        out.append(f"{r['namespace']}/{r['workload']} ({r['container']}, {r['replicas']} replicas, {r['qos_now']} now, confidence {r['confidence']})")
        lim = f"      limits: {{memory: {r['memory_request_mi']}Mi{', cpu: ' + str(int(round(r['cpu_limit'] * 1000))) + 'm' if r['cpu_limit'] else ''}}}"
        out += ["  resources:", f"    requests: {{cpu: {r['cpu_request_m']}m, memory: {r['memory_request_mi']}Mi}}", lim.replace("      ", "    ")]
        out += [f"  - {x}" for x in r["findings"]]
    out += ["", f"requested now: {f['current_cpu']:.1f} cores, {f['current_memory'] / GI:.1f} GiB. recommended: {f['recommended_cpu']:.1f} cores, "
                f"{f['recommended_memory'] / GI:.1f} GiB. difference: {f['freed_cpu']:.1f} cores, {f['freed_memory'] / GI:.1f} GiB."]
    if f["nodes_freed"] is not None:
        out.append(f"about {f['nodes_freed']} node(s) could be removed after rescheduling (needs both CPU and memory to fit).")
    if f["monthly_saving"] is not None:
        out.append(f"estimated saving at the prices you gave: {f['monthly_saving']:.0f} per month ({HOURS_PER_MONTH} hours).")
    out.append("Recommendations are a starting point: check them against startup spikes, batch peaks and recent changes, apply in a test namespace first, "
               "and prefer in-place resize or a rollout with a PodDisruptionBudget.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("usage")
    ap.add_argument("--node-cpu", type=float)
    ap.add_argument("--node-memory-gib", type=float)
    ap.add_argument("--price-cpu-hour", type=float)
    ap.add_argument("--price-gib-hour", type=float)
    ap.add_argument("--cpu-limit", choices=["none", "multiple"], default="none")
    a = ap.parse_args()
    try:
        data = load(open(a.usage).read())
        sys.stdout.write(report(data, node_cpu=a.node_cpu, node_memory=a.node_memory_gib * GI if a.node_memory_gib else None,
                                price_cpu_hour=a.price_cpu_hour, price_gib_hour=a.price_gib_hour, cpu_limit=a.cpu_limit))
    except (ValueError, OSError) as e:
        sys.exit(f"rightsize: {e}")
