#!/usr/bin/env python3
"""Judge etcd's database size against its quota and print the recovery order. Status: unit tested on fixture etcdctl output; never run
against a real etcd. It prints commands. It never runs them.

Input: `etcdctl endpoint status -w json --cluster` (a list of {Endpoint, Status{header, version, dbSize, leader, dbSizeInUse}}) and
optionally the text of `etcdctl alarm list` ("memberID:<id> alarm:NOSPACE").

Checked against the etcd blog "How to debug large db size issue?" (opened): the JSON shape above, dbSize minus dbSizeInUse being the
space a defragmentation reclaims, --quota-backend-bytes with a 2GB default and 8GB suggested maximum, the error "etcdserver: mvcc:
database space exceeded" and the NOSPACE alarm. Not checked: the default being exactly 2 GiB, the plain text of `alarm list`, and the
advice to avoid online defrag on etcd v3.5.0 to 3.5.5 (one vendor article, snippet).

Recovery order for NOSPACE: compact to the current revision, defragment ONE member at a time (followers first, the leader last) with
a status check between, disarm the alarm, check again. If the live data (dbSizeInUse) is itself near the quota, defrag cannot save you.

Use:  etcdctl endpoint status -w json --cluster | python3 etcd_space.py [--alarms alarms.txt] [--quota-bytes N]      (not run)
"""

import argparse
import json
import re
import sys

GIB = 1024 ** 3
ENDPOINT = re.compile(r"^https?://[A-Za-z0-9.\-]+:\d+$")


def parse_status(text):
    try:
        data = json.loads(text)
    except ValueError:
        raise ValueError("not JSON: expected the output of `etcdctl endpoint status -w json`")
    if not isinstance(data, list) or not data or not all(isinstance(x, dict) and "Endpoint" in x and "Status" in x for x in data):
        raise ValueError("expected a non-empty list of {Endpoint, Status} objects")
    out = []
    for x in data:
        st = x["Status"] or {}
        hdr = st.get("header") or {}
        size, inuse = st.get("dbSize"), st.get("dbSizeInUse")
        out.append({"endpoint": x["Endpoint"], "member_id": hdr.get("member_id"), "leader_id": st.get("leader"),
                    "is_leader": hdr.get("member_id") is not None and hdr.get("member_id") == st.get("leader"),
                    "version": st.get("version", ""), "db_size": size, "in_use": inuse,
                    "reclaimable": None if size is None or inuse is None else size - inuse, "revision": hdr.get("revision")})
    return out


def parse_alarms(text):
    return [(int(m), k) for m, k in re.findall(r"memberID:(\d+)\s+alarm:(\w+)", text or "")]


def assess(members, alarms, quota=2 * GIB, warn=0.8, crit=0.9):
    if quota <= 0:
        raise ValueError("quota must be positive")
    rows, top = [], 0.0
    for m in members:
        size = m["db_size"] or 0
        share = size / quota
        top = max(top, share)
        frag = None if m["reclaimable"] is None or not size else m["reclaimable"] / size
        rows.append({**m, "share": share, "fragmentation": frag})
    kinds = {k for _, k in alarms}
    if "CORRUPT" in kinds:
        state = "corrupt"
    elif "NOSPACE" in kinds or top >= 1.0:
        state = "nospace"
    elif top >= crit:
        state = "critical"
    elif top >= warn:
        state = "warning"
    else:
        state = "ok"
    return {"state": state, "quota": quota, "members": rows, "alarms": alarms, "max_share": top}


def _old(version):
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)", version or "")
    return bool(m) and (int(m[1]), int(m[2])) == (3, 5) and int(m[3]) <= 5


def plan(result):
    st, steps, notes = result["state"], [], []
    if st == "ok":
        return {"steps": steps, "notes": notes}
    if st == "corrupt":
        notes.append("CORRUPT alarm: do not compact or defragment. Stop writes, take a snapshot from a healthy member if one exists and "
                     "restore the damaged member from it. This needs a person, not a script.")
        return {"steps": steps, "notes": notes}
    ms = result["members"]
    for m in ms:
        if not ENDPOINT.match(str(m["endpoint"])):
            raise ValueError(f"endpoint {m['endpoint']!r} is not a plain http(s) host:port, refusing to put it in a command")
    rev = max((m["revision"] or 0) for m in ms)
    steps.append({"kind": "compact", "command": f"etcdctl compact {rev}", "why": "drop old revisions so defrag can give the space back"})
    order = sorted((m for m in ms if not m["is_leader"]), key=lambda m: m["endpoint"]) + [m for m in ms if m["is_leader"]]
    for i, m in enumerate(order):
        steps.append({"kind": "defrag", "command": f"etcdctl --endpoints={m['endpoint']} defrag",
                      "why": "leader, last" if m["is_leader"] else "follower"})
        if i < len(order) - 1:
            steps.append({"kind": "check", "command": f"etcdctl --endpoints={m['endpoint']} endpoint status -w table",
                          "why": "confirm this member is healthy and smaller before touching the next"})
    if st == "nospace":
        steps.append({"kind": "disarm", "command": "etcdctl alarm disarm", "why": "writes stay refused until the alarm is cleared"})
    steps.append({"kind": "check", "command": "etcdctl endpoint status -w table --cluster", "why": "final check of every member"})
    notes.append("Run each step by hand, one at a time, with --cacert, --cert and --key set as in your kubeadm etcd pod. Defragment one member "
                 "at a time: it blocks that member while it runs.")
    if max((m["in_use"] or 0) for m in ms) / result["quota"] >= 0.9:
        notes.append("defrag will not free enough: the live data itself is near the quota. Find what writes so much (large objects, "
                     "many Events) and fix it, or raise --quota-backend-bytes after that (the etcd blog suggests 8GB as a maximum).")
    if any(_old(m["version"]) for m in ms):
        notes.append("This etcd is v3.5.0 to 3.5.5. One vendor article (snippet) says online defrag has known issues there and to defragment "
                     "offline, one member at a time.")
    return {"steps": steps, "notes": notes}


def _mib(n):
    return "unknown" if n is None else f"{n / 1024 ** 2:.0f} MiB"


def report(result, pl):
    out = [f"etcd state: {result['state'].upper()} (quota {_mib(result['quota'])}, largest member {result['max_share'] * 100:.0f}% of it)"]
    for m in result["members"]:
        frag = "unknown" if m["fragmentation"] is None else f"{m['fragmentation'] * 100:.0f}%"
        out.append(f"  {m['endpoint']}{' (leader)' if m['is_leader'] else ''}: db {_mib(m['db_size'])}, in use {_mib(m['in_use'])}, "
                   f"reclaimable by defrag {_mib(m['reclaimable'])} ({frag}), version {m['version']}")
    for mid, kind in result["alarms"]:
        out.append(f"  alarm {kind} on member {mid}")
    if pl["steps"]:
        out += ["", "Recovery order (printed, not run; one member at a time):"]
        out += [f"  {i}. {s['command']}   # {s['why']}" for i, s in enumerate(pl["steps"], 1)]
    for n in pl["notes"]:
        out += ["", "Note: " + n]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--alarms", help="file with the text of `etcdctl alarm list`")
    ap.add_argument("--quota-bytes", type=int, default=2 * GIB)
    a = ap.parse_args()
    try:
        members = parse_status(sys.stdin.read())
        alarms = parse_alarms(open(a.alarms).read()) if a.alarms else []
        res = assess(members, alarms, quota=a.quota_bytes)
        sys.stdout.write(report(res, plan(res)))
    except (ValueError, OSError) as e:
        sys.exit(f"etcd_space: {e}")
    sys.exit({"ok": 0, "warning": 1}.get(res["state"], 2))
