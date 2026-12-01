"""Tests for the coding gate pairs (roadmap M25). Written before the solutions. Status: not run.

Run worked solutions:  python3 -m unittest coding.tests.test_gate
Run one pair blanked:  CODING_PRACTICE=1 python3 -m unittest coding.tests.test_gate.Pair3
The runner coding/gate/run.sh does the blanking and timing for you.
"""

import unittest

from coding.tests._load import load


class Pair1(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p1")

    def test_product_except_self(self):
        self.assertEqual(self.m.product_except_self([1, 2, 3, 4]), [24, 12, 8, 6])
        self.assertEqual(self.m.product_except_self([0, 4, 0]), [0, 0, 0])
        self.assertEqual(self.m.product_except_self([2, 0, 5]), [0, 10, 0])

    def test_longest_consecutive(self):
        self.assertEqual(self.m.longest_consecutive([100, 4, 200, 1, 3, 2]), 4)
        self.assertEqual(self.m.longest_consecutive([]), 0)
        self.assertEqual(self.m.longest_consecutive([1, 1, 2]), 2)


class Pair2(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p2")

    def test_spiral(self):
        self.assertEqual(self.m.spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), [1, 2, 3, 6, 9, 8, 7, 4, 5])
        self.assertEqual(self.m.spiral_order([[1, 2], [3, 4], [5, 6]]), [1, 2, 4, 6, 5, 3])
        self.assertEqual(self.m.spiral_order([]), [])

    def test_rotate(self):
        self.assertEqual(self.m.rotate([[1, 2], [3, 4]]), [[3, 1], [4, 2]])
        self.assertEqual(self.m.rotate([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), [[7, 4, 1], [8, 5, 2], [9, 6, 3]])


class Pair3(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p3")

    def test_search_range(self):
        self.assertEqual(self.m.search_range([5, 7, 7, 8, 8, 10], 8), (3, 4))
        self.assertEqual(self.m.search_range([5, 7, 7, 8, 8, 10], 6), (-1, -1))
        self.assertEqual(self.m.search_range([], 1), (-1, -1))

    def test_min_rate(self):
        # Jobs of these sizes must finish within h hours on one worker; smallest whole rate per hour.
        self.assertEqual(self.m.min_rate([3, 6, 7, 11], 8), 4)
        self.assertEqual(self.m.min_rate([30, 11, 23, 4, 20], 5), 30)
        self.assertEqual(self.m.min_rate([30, 11, 23, 4, 20], 6), 23)


class Pair4(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p4")

    def test_min_rooms(self):
        self.assertEqual(self.m.min_rooms([(0, 30), (5, 10), (15, 20)]), 2)
        self.assertEqual(self.m.min_rooms([(7, 10), (2, 4)]), 1)
        self.assertEqual(self.m.min_rooms([(1, 5), (5, 6)]), 1)

    def test_removals(self):
        self.assertEqual(self.m.removals_to_non_overlap([(1, 2), (2, 3), (3, 4), (1, 3)]), 1)
        self.assertEqual(self.m.removals_to_non_overlap([(1, 2), (1, 2), (1, 2)]), 2)
        self.assertEqual(self.m.removals_to_non_overlap([]), 0)


class Pair5(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p5")

    def test_paths(self):
        self.assertEqual(self.m.paths_with_obstacles([[0, 0, 0], [0, 1, 0], [0, 0, 0]]), 2)
        self.assertEqual(self.m.paths_with_obstacles([[0, 1], [0, 0]]), 1)
        self.assertEqual(self.m.paths_with_obstacles([[1]]), 0)

    def test_decode_ways(self):
        self.assertEqual(self.m.decode_ways("12"), 2)
        self.assertEqual(self.m.decode_ways("226"), 3)
        self.assertEqual(self.m.decode_ways("06"), 0)
        self.assertEqual(self.m.decode_ways("10"), 1)


class Pair6(unittest.TestCase):
    def setUp(self):
        self.m = load("gate_p6")

    def test_can_finish(self):
        self.assertTrue(self.m.can_finish(2, [(1, 0)]))
        self.assertFalse(self.m.can_finish(2, [(1, 0), (0, 1)]))
        self.assertTrue(self.m.can_finish(3, []))

    def test_minutes_to_spread(self):
        # 2 = failed node, 1 = healthy node, 0 = empty. A failure spreads to neighbours each minute.
        self.assertEqual(self.m.minutes_to_spread([[2, 1, 1], [1, 1, 0], [0, 1, 1]]), 4)
        self.assertEqual(self.m.minutes_to_spread([[2, 1, 1], [0, 1, 1], [1, 0, 1]]), -1)
        self.assertEqual(self.m.minutes_to_spread([[0, 2]]), 0)


if __name__ == "__main__":
    unittest.main()
