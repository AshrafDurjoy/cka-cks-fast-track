"""Infra-flavoured mediums (M19). Status: not run.

Pattern: parse defensively, group, then compute; consistent hashing so removing a node only moves its own keys.
Cold variant: p50/p95/p99 in one pass per route; add a node to the ring and count moved keys.
"""

import bisect
import hashlib
import math
import re
from collections import defaultdict

LINE = re.compile(r"^(GET|POST|PUT|DELETE|PATCH) (\S+) (\d+)ms$")


def percentile_by_route(lines, pct):
    """Nearest-rank percentile of latency per 'METHOD path'. Bad lines are skipped."""
    by_route = defaultdict(list)
    for line in lines:
        m = LINE.match(line.strip())
        if m:
            by_route[f"{m.group(1)} {m.group(2)}"].append(int(m.group(3)))
    out = {}
    for route, values in by_route.items():
        values.sort()
        rank = max(1, math.ceil(pct / 100 * len(values)))
        out[route] = values[rank - 1]
    return out


def _h(key):
    return int(hashlib.md5(key.encode()).hexdigest(), 16)


class HashRing:
    """Consistent hash ring with virtual nodes."""

    def __init__(self, nodes, vnodes=100):
        self.vnodes, self.points, self.owner = vnodes, [], {}
        for n in nodes:
            self.add(n)

    def add(self, node):
        for i in range(self.vnodes):
            p = _h(f"{node}#{i}")
            bisect.insort(self.points, p)
            self.owner[p] = node

    def remove(self, node):
        for i in range(self.vnodes):
            p = _h(f"{node}#{i}")
            self.points.remove(p)
            del self.owner[p]

    def node_for(self, key):
        i = bisect.bisect(self.points, _h(key)) % len(self.points)
        return self.owner[self.points[i]]
