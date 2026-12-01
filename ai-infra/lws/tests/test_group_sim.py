"""Tests for the multi-node group availability model. Written before group_sim.py. Status: not run.

Run: python3 ai-infra/lws/tests/test_group_sim.py   (stdlib only)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import group_sim as g  # noqa: E402

DAY = 86400


class Group(unittest.TestCase):
    def test_bigger_groups_are_down_more(self):
        a1 = g.group_availability(size=1, pod_mtbf_s=30 * DAY, restart_s=600)
        a8 = g.group_availability(size=8, pod_mtbf_s=30 * DAY, restart_s=600)
        self.assertLess(a8, a1)
        self.assertAlmostEqual(a8, 1 / (1 + 8 * 600 / (30 * DAY)), places=9)

    def test_at_least_k_of_r(self):
        self.assertAlmostEqual(g.at_least(k=1, r=2, a=0.9), 0.99)
        self.assertAlmostEqual(g.at_least(k=2, r=2, a=0.9), 0.81)

    def test_replicas_for_target(self):
        # need 4 groups serving; each 8-pod group restarts for 10 min when any pod fails (MTBF 30 days)
        r = g.replicas_needed(serving=4, target=0.999, size=8, pod_mtbf_s=30 * DAY, restart_s=600)
        self.assertGreater(r, 4)
        a = g.group_availability(8, 30 * DAY, 600)
        self.assertGreaterEqual(g.at_least(4, r, a), 0.999)
        self.assertLess(g.at_least(4, r - 1, a), 0.999)

    def test_monte_carlo_agrees_with_formula(self):
        a = g.group_availability(size=4, pod_mtbf_s=2 * DAY, restart_s=3600)
        sim = g.simulate(size=4, pod_mtbf_s=2 * DAY, restart_s=3600, horizon_s=400 * DAY, seed=3)
        self.assertAlmostEqual(sim, a, delta=0.01)


class Performance(unittest.TestCase):
    def test_10k_sizing_questions_under_one_second(self):
        t = time.perf_counter()
        for i in range(10_000):
            g.replicas_needed(serving=1 + i % 8, target=0.99, size=1 + i % 16, pod_mtbf_s=30 * DAY, restart_s=300)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
