"""Tests for binary_search, intervals, graphs, heaps. Written before the solutions. Status: not run."""

import unittest

from coding.tests._load import load

bs = load("binary_search")
iv = load("intervals")
gr = load("graphs")
hp = load("heaps")


class BinarySearch(unittest.TestCase):
    def test_search(self):
        self.assertEqual(bs.search([1, 3, 5, 7, 9], 7), 3)
        self.assertEqual(bs.search([1, 3, 5], 4), -1)
        self.assertEqual(bs.search([], 1), -1)

    def test_first_bad(self):
        self.assertEqual(bs.first_bad(10, lambda v: v >= 7), 7)
        self.assertEqual(bs.first_bad(1, lambda v: True), 1)

    def test_search_rotated(self):
        self.assertEqual(bs.search_rotated([4, 5, 6, 7, 0, 1, 2], 0), 4)
        self.assertEqual(bs.search_rotated([4, 5, 6, 7, 0, 1, 2], 3), -1)
        self.assertEqual(bs.search_rotated([1], 1), 0)


class Intervals(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(iv.merge([[1, 3], [8, 10], [2, 6], [15, 18]]), [[1, 6], [8, 10], [15, 18]])
        self.assertEqual(iv.merge([[1, 4], [4, 5]]), [[1, 5]])

    def test_insert(self):
        self.assertEqual(iv.insert([[1, 2], [3, 5], [6, 7], [8, 10]], [4, 8]), [[1, 2], [3, 10]])
        self.assertEqual(iv.insert([], [1, 2]), [[1, 2]])

    def test_max_concurrent(self):
        self.assertEqual(iv.max_concurrent([[0, 30], [5, 10], [15, 20]]), 2)
        self.assertEqual(iv.max_concurrent([[1, 2], [2, 3]]), 1)


class Graphs(unittest.TestCase):
    def test_islands(self):
        grid = ["11000", "11000", "00100", "00011"]
        self.assertEqual(gr.count_islands(grid), 3)
        self.assertEqual(gr.count_islands([]), 0)

    def test_apply_order(self):
        deps = {"vpc": [], "subnet": ["vpc"], "eks": ["subnet", "iam"], "iam": []}
        order = gr.apply_order(deps)
        self.assertLess(order.index("vpc"), order.index("subnet"))
        self.assertLess(order.index("subnet"), order.index("eks"))
        self.assertLess(order.index("iam"), order.index("eks"))

    def test_apply_order_cycle(self):
        with self.assertRaises(ValueError):
            gr.apply_order({"a": ["b"], "b": ["a"]})

    def test_fewest_hops(self):
        edges = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"], "e": []}
        self.assertEqual(gr.fewest_hops(edges, "a", "e"), 3)
        self.assertEqual(gr.fewest_hops(edges, "e", "a"), -1)


class Heaps(unittest.TestCase):
    def test_k_largest(self):
        self.assertEqual(hp.k_largest([3, 2, 1, 5, 6, 4], 2), [6, 5])

    def test_merge_sorted(self):
        self.assertEqual(hp.merge_sorted([[1, 4, 5], [1, 3, 4], [2, 6]]), [1, 1, 2, 3, 4, 4, 5, 6])

    def test_schedule_least_loaded(self):
        out = hp.schedule([("a", 4), ("b", 3), ("c", 2), ("d", 1)], ["n1", "n2"])
        self.assertEqual(out, {"a": "n1", "b": "n2", "c": "n2", "d": "n1"})


if __name__ == "__main__":
    unittest.main()
