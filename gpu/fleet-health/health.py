"""GPU fleet health: turn driver and telemetry signals into node actions, then plan them safely.
Status: unit tested on fake signals.

The Xid table is a teaching summary from memory and sweep snippets (cycle 35): Xid 48, 63 and 95 drain
and service, Xid 79 fell off the bus. NOT CHECKED against NVIDIA's Xid catalogue; check it before using
this anywhere real. Production systems doing this job: NVIDIA NVSentinel, the EKS node monitoring agent.

Actions, mildest first: none (the job's own bug), review (unknown), reset (GPU reset or reboot when idle),
drain (cordon, move work, investigate), rma (drain, then return the hardware).
"""

import math
import re

RANK = {"none": 0, "review": 1, "reset": 2, "drain": 3, "rma": 4}
XID = {
    13: ("none", "graphics engine exception, usually the application"),
    31: ("none", "GPU memory page fault, usually the application"),
    43: ("none", "GPU stopped processing, usually the application"),
    48: ("drain", "double-bit ECC error"),
    63: ("reset", "row remapping recorded, reset to apply"),
    64: ("rma", "row remapping failure"),
    74: ("drain", "NVLink error"),
    79: ("drain", "GPU has fallen off the bus"),
    94: ("none", "contained ECC error, the affected application was stopped"),
    95: ("drain", "uncontained ECC error"),
    119: ("reset", "GSP firmware timeout"),
}
ESCALATE = {48, 79, 95}  # twice within ESCALATE_WINDOW_S on one node: return the hardware
ESCALATE_WINDOW_S = 7 * 86400
HOT_C = 90
LINE = re.compile(r"NVRM: Xid \(PCI:([0-9a-fA-F:.]+)\): (\d+)")


def parse_kernel_line(node, line, ts):
    m = LINE.search(line)
    if not m:
        return None
    return {"node": node, "kind": "xid", "code": int(m.group(2)), "gpu": m.group(1), "ts": ts}


def _one(sig):
    kind = sig["kind"]
    if kind == "xid":
        action, what = XID.get(sig["code"], ("review", "unknown Xid, look it up"))
        return action, f"Xid {sig['code']}: {what}"
    if kind == "remap_pending":
        return "reset", "row remap pending: reset when idle to apply it"
    if kind == "temp":
        if sig["celsius"] >= HOT_C:
            return "drain", f"GPU at {sig['celsius']} C (limit {HOT_C}): cooling ticket"
        return "none", f"GPU at {sig['celsius']} C"
    return "review", f"unknown signal kind {kind}"


def classify(signals, now=None):
    out, seen = {}, {}
    for s in signals:
        action, reason = _one(s)
        node = s["node"]
        if s["kind"] == "xid" and s["code"] in ESCALATE:
            key = (node, s["code"])
            prev = seen.get(key)
            if prev is not None and s["ts"] - prev <= ESCALATE_WINDOW_S:
                action, reason = "rma", f"Xid {s['code']} twice within 7 days"
            seen[key] = s["ts"]
        d = out.setdefault(node, {"action": "none", "reasons": []})
        d["reasons"].append(reason)
        if RANK[action] > RANK[d["action"]]:
            d["action"] = action
    return out


def plan(decisions, nodes, max_drain_fraction=0.1, max_checkpoint_age_s=1800):
    pool_size, used, steps = {}, {}, []
    for n in nodes.values():
        pool_size[n["pool"]] = pool_size.get(n["pool"], 0) + 1
    order = sorted(decisions.items(), key=lambda kv: (-RANK[kv[1]["action"]], kv[0]))
    for node, d in order:
        action = d["action"]
        if action == "none":
            continue
        info = nodes.get(node, {"pool": "unknown", "job": None, "checkpoint_age_s": None})
        do = {"review": ["page on-call to look"], "reset": ["cordon", "wait for idle", "GPU reset", "uncordon"],
              "drain": ["cordon", "drain"], "rma": ["cordon", "drain", "open RMA ticket"]}[action]
        step = {"node": node, "action": action, "do": do, "why": d["reasons"], "when": "now", "first": None}
        if action in ("drain", "rma"):
            job, age = info.get("job"), info.get("checkpoint_age_s")
            budget = max(1, math.floor(pool_size.get(info["pool"], 1) * max_drain_fraction))
            if job and (age is None or age > max_checkpoint_age_s):
                step["when"] = f"after checkpoint ({job} last saved {age} s ago)"
                step["first"] = f"ask {job} to checkpoint"
            elif used.get(info["pool"], 0) >= budget:
                step["when"] = f"deferred: pool {info['pool']} drain budget {budget} used"
            else:
                used[info["pool"]] = used.get(info["pool"], 0) + 1
        steps.append(step)
    return steps


def rma_ticket(node, decision, serial, gpu):
    reasons = "; ".join(decision["reasons"])
    return (f"RMA request: node {node}, GPU {gpu}, serial {serial}\n"
            f"Symptoms: {reasons}\n"
            "Evidence attached: nvidia-bug-report.log.gz, dcgmi diag -r 3 output, kernel log excerpt with Xid lines\n"
            "Node state: cordoned and drained; workloads moved\n"
            "Requested: replace GPU or baseboard per vendor process")
