"""Unit tests for the cache-affinity router. Written before router.py. Status: not run.

Run: python3 ai-infra/llm-d/tests/test_router.py   (stdlib only)
"""

import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import router  # noqa: E402

B = ["http://pool-a", "http://pool-b", "http://pool-c"]


def body(system, user="hi"):
    return {"model": "m", "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}


class Affinity(unittest.TestCase):
    def test_same_prefix_same_backend(self):
        r = router.Router(B)
        a = r.pick(body("You are a support bot for Shop.", "where is my order"))
        b = r.pick(body("You are a support bot for Shop.", "refund please"))
        self.assertEqual(a, b)  # shared system prompt: its KV cache is reused on one backend

    def test_prefix_key_ignores_the_changing_tail(self):
        k1 = router.prefix_key(body("SYS", "question one"))
        k2 = router.prefix_key(body("SYS", "question two"))
        self.assertEqual(k1, k2)

    def test_spread_across_many_prefixes(self):
        r = router.Router(B)
        counts = Counter(r.pick(body(f"tenant-{i} system prompt")) for i in range(3000))
        for b in B:
            self.assertGreater(counts[b], 800)  # roughly a third each

    def test_failover_moves_only_the_dead_backends_keys(self):
        r = router.Router(B)
        before = {i: r.pick(body(f"t{i}")) for i in range(500)}
        r.mark_down("http://pool-b")
        after = {i: r.pick(body(f"t{i}")) for i in range(500)}
        for i in before:
            if before[i] != "http://pool-b":
                self.assertEqual(before[i], after[i])  # healthy keys keep their cache
            else:
                self.assertNotEqual(after[i], "http://pool-b")

    def test_recovered_backend_takes_its_keys_back(self):
        r = router.Router(B)
        k = body("x")
        first = r.pick(k)
        r.mark_down(first)
        r.mark_up(first)
        self.assertEqual(r.pick(k), first)

    def test_all_down_raises(self):
        r = router.Router(["http://only"])
        r.mark_down("http://only")
        with self.assertRaises(router.NoBackend):
            r.pick(body("x"))


class Load(unittest.TestCase):
    def test_overloaded_backend_spills_to_next_choice(self):
        r = router.Router(B, max_in_flight=2)
        k = body("hot tenant")
        home = r.pick(k)
        r.in_flight[home] = 2
        spill = r.pick(k)
        self.assertNotEqual(spill, home)
        self.assertEqual(spill, r.ranked(router.prefix_key(k))[1])  # second choice, still stable


if __name__ == "__main__":
    unittest.main()
