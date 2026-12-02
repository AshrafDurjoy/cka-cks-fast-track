"""Tests for the ring all-reduce model. Written before allreduce.py. Status: not run.

Run: python3 -m unittest tools.python.tests.test_allreduce
"""

import time
import unittest

from tools.python import allreduce as ar

GB = 1e9


class Ring(unittest.TestCase):
    def test_equal_links(self):
        # 2(n-1) steps, each moves S/n over the link: 14 x (1 GB / 8) / 50 GB/s = 35 ms, no latency
        t = ar.ring_time(1 * GB, [50 * GB] * 8, latency_s=0)
        self.assertAlmostEqual(t, 0.035, places=6)

    def test_one_slow_link_sets_the_pace(self):
        fast = ar.ring_time(1 * GB, [50 * GB] * 8, latency_s=0)
        slow = ar.ring_time(1 * GB, [50 * GB] * 7 + [5 * GB], latency_s=0)
        self.assertAlmostEqual(slow / fast, 10.0, places=6)

    def test_latency_term_dominates_small_messages(self):
        t = ar.ring_time(1024, [50 * GB] * 8, latency_s=5e-6)
        self.assertAlmostEqual(t, 14 * 5e-6, delta=1e-7)

    def test_bus_bandwidth_matches_link_speed(self):
        # nccl-tests busbw = algbw x 2(n-1)/n; with no latency it equals the slowest link
        t = ar.ring_time(1 * GB, [50 * GB] * 8, latency_s=0)
        self.assertAlmostEqual(ar.bus_bandwidth(1 * GB, 8, t), 50 * GB, delta=1)


class Job(unittest.TestCase):
    def test_step_slowdown_without_overlap(self):
        s = ar.step_slowdown(compute_s=0.5, grad_bytes=2 * GB, links=[50 * GB] * 7 + [5 * GB], healthy_gbps=50 * GB)
        self.assertGreater(s, 1.5)  # 0.5 + 0.7 vs 0.5 + 0.07

    def test_find_slow_links_from_nccl_tests(self):
        busbw = {"n1-n2": 48.1, "n2-n3": 47.9, "n3-n4": 12.0, "n4-n1": 48.4}
        self.assertEqual(ar.slow_links(busbw, fraction=0.8), ["n3-n4"])


class Performance(unittest.TestCase):
    def test_100k_models_under_one_second(self):
        links = [50 * GB] * 64
        t = time.perf_counter()
        for i in range(100_000):
            ar.ring_time(GB + i, links, latency_s=5e-6)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
