#!/usr/bin/env python3
"""Read a cgroup v2 memory group and explain the numbers in plain words. Status: unit tested on fixture files; never run on a
real container.

Files read from the group directory: memory.current, memory.max, memory.high, memory.stat, memory.events.

Working model used here (not checked against the kernel docs or cAdvisor source; search snippets describe it this way):
- working set = memory.current minus inactive_file. The snippets say the working set includes active file cache, while RSS mostly
  reflects application memory (anon). The working set is the figure to watch for OOM risk, not raw usage, because the kernel can
  reclaim inactive page cache before it kills anything.
- memory.events: `high` counts times the group went over memory.high (processes are slowed, not killed), `max` counts times it
  hit memory.max, `oom_kill` counts processes the kernel killed.

Use:  python3 memstat.py /sys/fs/cgroup/<group>      (not run)
      python3 memstat.py --trend GROUP_A GROUP_B SECONDS   (two snapshots of the same group, saved earlier)
"""

import os
import sys

MIB = 1024 * 1024
FILES = ("memory.current", "memory.max", "memory.high", "memory.stat", "memory.events")


def _num(text, name):
    t = text.strip()
    if t == "max":
        return None
    try:
        return int(t)
    except ValueError:
        raise ValueError(f"{name} does not hold a number: {t[:40]!r}")


def _kv(text, name):
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2:
            try:
                out[parts[0]] = int(parts[1])
            except ValueError:
                raise ValueError(f"{name} has a bad line: {line[:40]!r}")
    return out


def read(path):
    texts = {}
    for n in FILES:
        try:
            with open(os.path.join(path, n)) as f:
                texts[n] = f.read()
        except OSError:
            raise ValueError(f"cannot read {n} in {path}")
    cur = _num(texts["memory.current"], "memory.current")
    if cur is None:
        raise ValueError("memory.current is 'max'")
    return {"current": cur, "max": _num(texts["memory.max"], "memory.max"), "high": _num(texts["memory.high"], "memory.high"),
            "stat": _kv(texts["memory.stat"], "memory.stat"), "events": _kv(texts["memory.events"], "memory.events")}


def working_set(s):
    return max(0, s["current"] - s["stat"].get("inactive_file", 0))


def headroom(s):
    return None if s["max"] is None else s["max"] - working_set(s)


def _mib(n):
    return f"{n / MIB:.0f} MiB"


def explain(s):
    st, ev = s["stat"], s["events"]
    anon, file = st.get("anon", 0), st.get("file", 0)
    ws = working_set(s)
    out = [f"Usage {_mib(s['current'])}: application memory (anon) {_mib(anon)}, page cache (file) {_mib(file)}. "
           f"Working set {_mib(ws)}."]
    if s["max"] is None:
        out.append("There is no memory limit on this group, so it cannot be OOM killed by its own limit (the node can still run out).")
    else:
        ratio = ws / s["max"] if s["max"] else 1.0
        out.append(f"Limit {_mib(s['max'])}, working set is {ratio * 100:.0f}% of it, headroom {_mib(headroom(s))}.")
        if ratio >= 0.9:
            out.append("The working set is close to the limit: the next allocation may trigger an OOM kill. Raise the limit or find what holds the memory.")
        elif file > anon and s["current"] / s["max"] >= 0.8:
            out.append("Usage looks high but most of it is page cache, which the kernel reclaims under pressure. This is not a leak and not an OOM risk by itself.")
    if file > anon and s["max"] is None:
        out.append("Most memory is page cache, which is reclaimable: not a leak.")
    if s["high"] is not None and ev.get("high", 0) > 0:
        out.append(f"memory.high was crossed {ev['high']} times: processes are slowed by reclaim before any kill. Latency, not restarts, is the symptom.")
    n = ev.get("oom_kill", 0)
    if n:
        out.append(f"{n} OOM kill{'s' if n != 1 else ''} happened in this group. Check which process was killed (kernel log) and compare with the working set above.")
    return "\n".join(out) + "\n"


def trend(a, b, seconds):
    if seconds <= 0:
        raise ValueError("seconds must be positive")
    per_min = (b["stat"].get("anon", 0) - a["stat"].get("anon", 0)) / seconds * 60
    eta = None
    if b["max"] is not None and per_min > 0:
        eta = max(0, b["max"] - working_set(b)) / per_min
    return {"anon_mib_per_min": per_min / MIB, "minutes_to_limit": eta}


if __name__ == "__main__":
    args = sys.argv[1:]
    try:
        if len(args) == 4 and args[0] == "--trend":
            t = trend(read(args[1]), read(args[2]), float(args[3]))
            msg = f"Anon memory grows {t['anon_mib_per_min']:.1f} MiB per minute."
            if t["minutes_to_limit"] is not None:
                msg += f" At this rate the limit is reached in about {t['minutes_to_limit']:.0f} minutes."
            print(msg)
        elif len(args) == 1:
            sys.stdout.write(explain(read(args[0])))
        else:
            sys.exit(__doc__)
    except ValueError as e:
        sys.exit(f"memstat: {e}")
