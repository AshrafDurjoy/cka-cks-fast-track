"""Infrastructure parsing. Worked solutions. Status: not run.

Pattern: the "practical scripting" round in SRE and platform interviews. Read text or JSON,
be strict about what you accept, return plain data you can test.
"""

import ipaddress
import re
from collections import Counter

LEVEL = re.compile(r"^\S+\s+(DEBUG|INFO|WARN|ERROR)\b")
ACCESS = re.compile(r'^\S+ \S+ \S+ \[[^\]]+\] "(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) ')


def count_levels(text):
    """Count log lines per level. Ignore lines that do not match.

    Pattern: one compiled regex, Counter.
    Cold variant: count ERROR lines per minute and return the worst minute.
    """
    c = Counter()
    for line in text.splitlines():
        m = LEVEL.match(line)
        if m:
            c[m.group(1)] += 1
    return dict(c)


def status_summary(text):
    """From combined-format access log lines: requests per status class, 5xx error rate,
    and the paths with the most 5xx responses.

    Pattern: parse once, aggregate twice.
    Cold variant: p95 response size per path.
    """
    classes, bad_paths, total, errors = Counter(), Counter(), 0, 0
    for line in text.splitlines():
        m = ACCESS.match(line)
        if not m:
            continue
        total += 1
        cls = m.group("status")[0] + "xx"
        classes[cls] += 1
        if cls == "5xx":
            errors += 1
            bad_paths[m.group("path")] += 1
    return {
        "by_class": dict(classes),
        "error_rate": errors / total if total else 0.0,
        "top_paths_5xx": bad_paths.most_common(3),
    }


def not_ready_pods(data):
    """From `kubectl get pods -A -o json`, return "namespace/name" of pods without Ready=True.

    Pattern: walk JSON defensively with .get, because real objects miss fields.
    Cold variant: group them by node and by owner (ReplicaSet or StatefulSet).
    """
    out = []
    for p in data.get("items", []):
        conds = p.get("status", {}).get("conditions", []) or []
        ready = any(c.get("type") == "Ready" and c.get("status") == "True" for c in conds)
        if not ready:
            meta = p.get("metadata", {})
            out.append(f'{meta.get("namespace", "")}/{meta.get("name", "")}')
    return out


def overlapping_cidrs(cidrs):
    """Pairs of CIDR blocks that overlap, in input order. Useful before peering VPCs or
    attaching them to a transit gateway.

    Pattern: standard library ipaddress; compare each pair (fine for hundreds of blocks).
    Cold variant: sort by start address and do it in O(n log n).
    """
    nets = [ipaddress.ip_network(c, strict=False) for c in cidrs]
    out = []
    for i in range(len(nets)):
        for j in range(i + 1, len(nets)):
            if nets[i].overlaps(nets[j]):
                out.append((cidrs[i], cidrs[j]))
    return out


def semver_sort(versions):
    """Sort version strings like "v1.10.0" and "1.9.12" numerically, keeping their spelling.

    Pattern: sort with a key that turns text into a tuple of ints. "1.10" must sort after "1.9".
    Cold variant: pick the newest patch of a given minor (what an upgrade script needs).
    """
    def key(v):
        return tuple(int(x) for x in v.lstrip("v").split("-")[0].split("."))
    return sorted(versions, key=key)
