"""Performance test: simulated prefix-cache hit rate with affinity routing vs round robin.
Each backend keeps an LRU cache of 50 prefixes; 200 tenants with skewed traffic send 20,000
requests over 4 backends. Affinity must beat round robin by at least 20 points of hit rate.
Status: runs on the build laptop. The threshold is a starting guess.

Run: python3 ai-infra/llm-d/tests/test_hitrate.py
"""

import os
import random
import sys
import unittest
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import router  # noqa: E402

BACKENDS = [f"http://pool-{i}" for i in range(4)]
CACHE_SLOTS = 50
MIN_GAIN = 0.20


def simulate(policy, requests):
    caches = {b: OrderedDict() for b in BACKENDS}
    r = router.Router(BACKENDS)
    hits = 0
    for i, body in enumerate(requests):
        b = r.pick(body) if policy == "affinity" else BACKENDS[i % len(BACKENDS)]
        key = router.prefix_key(body)
        c = caches[b]
        if key in c:
            hits += 1
            c.move_to_end(key)
        else:
            c[key] = True
            if len(c) > CACHE_SLOTS:
                c.popitem(last=False)
    return hits / len(requests)


class HitRate(unittest.TestCase):
    def test_affinity_beats_round_robin(self):
        rng = random.Random(7)
        tenants = [f"system prompt for tenant {t}" for t in range(200)]
        weights = [1 / (t + 1) for t in range(200)]  # a few hot tenants, a long tail
        reqs = [{"messages": [{"role": "system", "content": rng.choices(tenants, weights)[0]},
                              {"role": "user", "content": f"q{i}"}]} for i in range(20000)]
        aff, rr = simulate("affinity", reqs), simulate("round_robin", reqs)
        print(f"\nprefix cache hit rate: affinity {aff:.0%}, round robin {rr:.0%}")
        self.assertGreaterEqual(aff - rr, MIN_GAIN)


if __name__ == "__main__":
    unittest.main()
