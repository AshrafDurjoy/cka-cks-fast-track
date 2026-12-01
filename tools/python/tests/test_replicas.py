"""Tests for the replica calculator. Written before replicas.py. Status: not run.

Run: python3 -m unittest tools.python.tests.test_replicas
"""

import time
import unittest

from tools.python import replicas as r


class Little(unittest.TestCase):
    def test_in_flight_is_rate_times_latency(self):
        self.assertAlmostEqual(r.in_flight(rate_per_s=20, latency_s=1.5), 30)

    def test_replicas_with_headroom(self):
        # 30 in flight, 8 per replica at 70% target = 5.6 per replica -> 6 replicas
        self.assertEqual(r.replicas(rate_per_s=20, latency_s=1.5, per_replica=8, target_util=0.7), 6)

    def test_bounds(self):
        self.assertEqual(r.replicas(0, 1, 8, min_replicas=1), 1)
        self.assertEqual(r.replicas(10_000, 1, 8, max_replicas=10), 10)

    def test_zero_traffic_can_scale_to_zero(self):
        self.assertEqual(r.replicas(0, 1, 8, min_replicas=0), 0)


class ScaleToZero(unittest.TestCase):
    def test_worth_it_when_idle_long_and_cold_start_tolerable(self):
        v = r.scale_to_zero_verdict(idle_fraction=0.8, cold_start_s=20, p99_budget_s=30, hourly_cost=3.0)
        self.assertTrue(v["scale_to_zero"])
        self.assertAlmostEqual(v["saving_per_day"], 3.0 * 24 * 0.8)

    def test_not_when_cold_start_breaks_slo(self):
        v = r.scale_to_zero_verdict(idle_fraction=0.8, cold_start_s=120, p99_budget_s=5, hourly_cost=3.0)
        self.assertFalse(v["scale_to_zero"])
        self.assertIn("cold start", v["why"])


class Performance(unittest.TestCase):
    def test_100k_under_one_second(self):
        t = time.perf_counter()
        for i in range(100_000):
            r.replicas(i % 500, 0.5 + (i % 7) / 10, 4 + i % 8)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
