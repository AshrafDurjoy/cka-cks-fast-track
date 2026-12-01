"""Idle GPU finder, reap plan and allocated-vs-used cost per team. Status: unit tested on fake samples.

Rules (from sweep cycle 44 snippets, not checked against NVIDIA docs):
- DCGM_FI_DEV_GPU_UTIL only says a kernel was running; use SM activity (DCGM_FI_PROF_SM_ACTIVE) to see work.
- "Under 5% once" is wrong: data loading and bursty inference look idle. Require idle for a whole window.
- dcgm-exporter metrics scraped with honor_labels off carry the exporter's own pod in `pod` and the
  workload in `exported_pod`; prefer the exported_* labels.

Input: a list of samples {labels, ts, util (0-100), sm_active (0-1)} exported from Prometheus.
"""

IDLE_SM = 0.05


def workload(labels):
    ns = labels.get("exported_namespace") or labels.get("namespace", "?")
    pod = labels.get("exported_pod") or labels.get("pod", "?")
    return ns, pod


def _group(samples):
    out = {}
    for s in samples:
        out.setdefault(workload(s["labels"]), []).append(s)
    for v in out.values():
        v.sort(key=lambda s: s["ts"])
    return out


def _is_idle(s):
    # SM activity decides; GPU_UTIL can be high while SMs do almost nothing, so it never proves work.
    return s["sm_active"] < IDLE_SM


def find_idle(samples, window_s=3600):
    found = []
    for (ns, pod), ss in _group(samples).items():
        start = None
        for s in ss:
            if _is_idle(s):
                start = s["ts"] if start is None else start
            else:
                start = None
        if start is not None and ss[-1]["ts"] - start >= window_s:
            lab = ss[-1]["labels"]
            found.append({"namespace": ns, "pod": pod, "team": lab.get("team", "unknown"),
                          "kind": lab.get("kind", "unknown"), "keep": lab.get("keep") == "true",
                          "idle_s": ss[-1]["ts"] - start, "gpus": int(lab.get("gpus", "1"))})
    return sorted(found, key=lambda f: (f["namespace"], f["pod"]))


def reap_plan(found, grace_s=7200):
    plan = []
    for f in found:
        if f["keep"]:
            action = "skip (keep)"
        elif f["kind"] == "inference":
            action = "report"  # scaling serving is the autoscaler's job (KEDA, KServe), not the reaper's
        elif f["kind"] == "training":
            action = "page-owner"  # a training job idle for an hour is usually stuck, not finished
        elif f["idle_s"] >= grace_s:
            action = "scale-to-zero"
        else:
            action = "warn"
        plan.append(dict(f, action=action))
    return plan


def cost_report(samples, rate_per_gpu_hour):
    rep = {}
    for (_ns, _pod), ss in _group(samples).items():
        lab = ss[-1]["labels"]
        gpus = int(lab.get("gpus", "1"))
        team = rep.setdefault(lab.get("team", "unknown"), {"allocated_gpu_h": 0.0, "used_gpu_h": 0.0})
        for a, b in zip(ss, ss[1:]):
            h = (b["ts"] - a["ts"]) / 3600 * gpus
            team["allocated_gpu_h"] += h
            team["used_gpu_h"] += h * a["sm_active"]
    for t in rep.values():
        t["allocated_cost"] = round(t["allocated_gpu_h"] * rate_per_gpu_hour, 2)
        t["idle_cost"] = round((t["allocated_gpu_h"] - t["used_gpu_h"]) * rate_per_gpu_hour, 2)
    return rep
