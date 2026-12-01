"""Tests for the Phase 1 medium set (roadmap M19). Written before the solutions. Status: not run.

Run all:   python3 -m unittest coding.tests.test_phase1
Practice:  CODING_PRACTICE=1 python3 -m unittest coding.tests.test_phase1
"""

import unittest

from coding.tests._load import load

dp = load("dp")
tr = load("trees")
bt = load("backtracking")
wg = load("weighted_graphs")
ds = load("design")
sm = load("strings_medium")
ip = load("infra_phase1")


class DP(unittest.TestCase):
    def test_coin_change(self):
        self.assertEqual(dp.coin_change([1, 2, 5], 11), 3)
        self.assertEqual(dp.coin_change([2], 3), -1)
        self.assertEqual(dp.coin_change([1], 0), 0)

    def test_lis(self):
        self.assertEqual(dp.longest_increasing([10, 9, 2, 5, 3, 7, 101, 18]), 4)
        self.assertEqual(dp.longest_increasing([7, 7, 7]), 1)
        self.assertEqual(dp.longest_increasing([]), 0)

    def test_word_break(self):
        self.assertTrue(dp.word_break("kubectlapply", ["kube", "kubectl", "apply"]))
        self.assertFalse(dp.word_break("catsandog", ["cats", "dog", "sand", "and", "cat"]))


class Trees(unittest.TestCase):
    def setUp(self):
        #        5
        #      3   8
        #     2 4    9
        self.root = tr.build([5, 3, 8, 2, 4, None, 9])

    def test_level_order(self):
        self.assertEqual(tr.level_order(self.root), [[5], [3, 8], [2, 4, 9]])
        self.assertEqual(tr.level_order(None), [])

    def test_right_side_view(self):
        self.assertEqual(tr.right_side_view(self.root), [5, 8, 9])

    def test_kth_smallest(self):
        self.assertEqual(tr.kth_smallest(self.root, 1), 2)
        self.assertEqual(tr.kth_smallest(self.root, 4), 5)
        self.assertEqual(tr.kth_smallest(self.root, 6), 9)


class Backtracking(unittest.TestCase):
    def test_subsets(self):
        self.assertEqual(sorted(map(sorted, bt.subsets([1, 2, 3]))),
                         sorted([[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]]))

    def test_permutations(self):
        self.assertEqual(sorted(bt.permutations([1, 2, 3])),
                         [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]])

    def test_combination_sum(self):
        self.assertEqual(sorted(map(sorted, bt.combination_sum([2, 3, 6, 7], 7))), [[2, 2, 3], [7]])


class WeightedGraphs(unittest.TestCase):
    def test_network_delay(self):
        edges = [("a", "b", 1), ("a", "c", 4), ("b", "c", 2), ("c", "d", 1)]
        self.assertEqual(wg.network_delay(edges, "a"), 4)
        self.assertEqual(wg.network_delay([("a", "b", 1), ("c", "d", 1)], "a"), -1)

    def test_components(self):
        self.assertEqual(wg.components(5, [(0, 1), (1, 2), (3, 4)]), 2)
        self.assertEqual(wg.components(3, []), 3)

    def test_grid_shortest_path(self):
        grid = ["..#",
                ".##",
                "..."]
        self.assertEqual(wg.grid_shortest_path(grid), 4)
        self.assertEqual(wg.grid_shortest_path([".#", "#."]), -1)


class Design(unittest.TestCase):
    def test_lru(self):
        c = ds.LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        self.assertEqual(c.get("a"), 1)
        c.put("c", 3)  # evicts b
        self.assertIsNone(c.get("b"))
        self.assertEqual(c.get("c"), 3)

    def test_token_bucket(self):
        now = [0.0]
        b = ds.TokenBucket(rate=1.0, capacity=2, clock=lambda: now[0])
        self.assertTrue(b.allow())
        self.assertTrue(b.allow())
        self.assertFalse(b.allow())
        now[0] = 1.5
        self.assertTrue(b.allow())
        self.assertFalse(b.allow())

    def test_time_map(self):
        m = ds.TimeMap()
        m.set("img", "v1", 10)
        m.set("img", "v2", 20)
        self.assertEqual(m.get("img", 15), "v1")
        self.assertEqual(m.get("img", 25), "v2")
        self.assertEqual(m.get("img", 5), "")


class StringsMedium(unittest.TestCase):
    def test_longest_palindrome(self):
        self.assertIn(sm.longest_palindrome("babad"), ("bab", "aba"))
        self.assertEqual(sm.longest_palindrome("cbbd"), "bb")

    def test_decode_string(self):
        self.assertEqual(sm.decode_string("3[a]2[bc]"), "aaabcbc")
        self.assertEqual(sm.decode_string("2[a2[c]]"), "accacc")

    def test_min_window(self):
        self.assertEqual(sm.min_window("ADOBECODEBANC", "ABC"), "BANC")
        self.assertEqual(sm.min_window("a", "aa"), "")


class InfraPhase1(unittest.TestCase):
    def test_p99_by_route(self):
        lines = [f"GET /api {ms}ms" for ms in range(1, 101)] + ["POST /login 7ms", "garbage"]
        out = ip.percentile_by_route(lines, 99)
        self.assertEqual(out["GET /api"], 99)
        self.assertEqual(out["POST /login"], 7)

    def test_hash_ring_stable(self):
        ring = ip.HashRing(["n1", "n2", "n3"], vnodes=50)
        keys = [f"pod-{i}" for i in range(300)]
        before = {k: ring.node_for(k) for k in keys}
        self.assertEqual(set(before.values()), {"n1", "n2", "n3"})
        ring.remove("n3")
        moved = [k for k in keys if before[k] != "n3" and ring.node_for(k) != before[k]]
        self.assertEqual(moved, [])


if __name__ == "__main__":
    unittest.main()
