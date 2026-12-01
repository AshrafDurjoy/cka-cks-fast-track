#!/usr/bin/env python3
"""Explain dropped network flows from Hubble JSON output, in plain words. Status: unit tested on fixture flows.

Input: lines from `hubble observe -o json` (one JSON object per line; either {"flow": {...}} or the bare flow).
Field names (verdict, drop_reason_desc, traffic_direction, source.namespace, source.pod_name, IP.source,
l4.<PROTO>.destination_port) are from memory of the Hubble flow format and were NOT checked: the Cilium docs page
opened returned only navigation. Check one real line from your cluster before trusting the output.

Use:  hubble observe --verdict DROPPED -o json | python3 hubble_explain.py      (not run)
"""

import json
import sys
from collections import Counter


def parse(lines):
    """Return (flows, bad_line_count). Blank lines are ignored."""
    flows, bad = [], 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            bad += 1
            continue
        f = d.get("flow", d) if isinstance(d, dict) else None
        if isinstance(f, dict) and "verdict" in f:
            flows.append(f)
        else:
            bad += 1
    return flows, bad


def dropped(flows):
    return [f for f in flows if f.get("verdict") == "DROPPED"]


def _endpoint(f, side):
    ep = f.get(side) or {}
    ns, pod = ep.get("namespace"), ep.get("pod_name")
    if pod:
        return f"{ns}/{pod}" if ns else pod
    ip = (f.get("IP") or {}).get("source" if side == "source" else "destination")
    return ip or "unknown"


def _l4(f):
    l4 = f.get("l4") or {}
    for proto, body in l4.items():
        if isinstance(body, dict):
            return proto, body.get("destination_port", 0)
    return "?", 0


def summarize(drops):
    """Group dropped flows by (source, destination, protocol, port, direction, reason); most frequent first."""
    c = Counter()
    for f in drops:
        proto, port = _l4(f)
        c[(_endpoint(f, "source"), _endpoint(f, "destination"), proto, port,
           f.get("traffic_direction", "?"), f.get("drop_reason_desc", "UNKNOWN"))] += 1
    out = [{"source": k[0], "destination": k[1], "proto": k[2], "port": k[3], "direction": k[4], "reason": k[5], "count": n}
           for k, n in c.items()]
    out.sort(key=lambda g: (-g["count"], g["source"], g["destination"], g["port"]))
    return out


def explain(g):
    head = f"{g['count']}x {g['source']} -> {g['destination']} {g['proto']}/{g['port']} ({g['direction'].lower()}, {g['reason']})"
    if g["reason"] != "POLICY_DENIED":
        return head + "\n  Reason not explained here. Look it up in the Cilium drop reasons list and check the agent logs."
    if g["port"] == 53 and g["direction"] == "EGRESS":
        why = ("DNS is blocked. A network policy selects the source pod and has an egress section, so egress is default deny "
               "for that pod, and nothing allows port 53. Add an egress rule to the DNS pods (kube-dns in kube-system) "
               "on port 53 for UDP and TCP.")
    elif g["direction"] == "INGRESS":
        why = ("A network policy selects the destination pod and has an ingress section, so ingress is default deny for it. "
               "Policies add up: some policy must have a rule that allows this source and port. Check the source's labels "
               "and namespace against each rule.")
    else:
        why = ("A network policy selects the source pod and has an egress section, so egress is default deny for it. "
               "Policies add up: some policy must have an egress rule that allows this destination and port.")
    return head + "\n  " + why


def report(lines):
    flows, bad = parse(lines)
    drops = dropped(flows)
    out = [f"{len(flows)} flows read, {len(drops)} dropped" + (f", {bad} line{'s' if bad != 1 else ''} not understood" if bad else "") + "."]
    if not drops:
        out.append("No dropped flows. If traffic still fails, the cause is not a policy drop: check DNS, Service endpoints and ports.")
        return "\n".join(out)
    out.append("")
    out += [explain(g) + "\n" for g in summarize(drops)]
    return "\n".join(out).rstrip() + "\n"


if __name__ == "__main__":
    sys.stdout.write(report(sys.stdin))
