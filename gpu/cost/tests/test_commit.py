"""Tests for the GPU commitment calculator. Written before commit.py. Status: not run.

Run: python3 gpu/cost/tests/test_commit.py   (stdlib only)
"""

import json
import math
import os
import random
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import commit as c  # noqa: E402

P = {"committed": 1.5, "on_demand": 4.0, "spot": 1.2}


class BreakEven(unittest.TestCase):
    def test_break_even_is_the_price_ratio(self):
        self.assertAlmostEqual(c.break_even_utilisation(1.5, 4.0), 0.375)

    def test_cheaper_on_demand_raises_the_bar(self):
        self.assertGreater(c.break_even_utilisation(1.5, 3.0), c.break_even_utilisation(1.5, 4.0))


class Mix(unittest.TestCase):
    DEMAND = [10] * 12 + [2] * 12  # busy half the day, quiet half

    def test_cost_parts(self):
        r = c.cost(self.DEMAND, commit=2, prices=P, spot_share=0.0)
        self.assertAlmostEqual(r["committed"], 2 * 24 * 1.5)
        self.assertAlmostEqual(r["overflow"], 8 * 12 * 4.0)
        self.assertEqual(r["idle_committed_gpu_h"], 0)

    def test_commit_to_peak_when_peak_is_used_above_break_even(self):
        best = c.best_commit(self.DEMAND, P, spot_share=0.0)
        self.assertEqual(best["commit"], 10)  # the peak is used 50% of hours, break-even is 37.5%
        self.assertEqual(best["idle_committed_gpu_h"], 8 * 12)

    def test_spot_for_checkpointed_overflow_lowers_the_best_commit(self):
        no_spot = c.best_commit(self.DEMAND, P, spot_share=0.0)["commit"]
        with_spot = c.best_commit(self.DEMAND, P, spot_share=1.0)["commit"]
        self.assertLess(with_spot, no_spot)  # spot at 1.2 beats a 1.5 commitment used half the time

    def test_best_commit_matches_the_quantile_rule(self):
        random.seed(7)
        demand = [max(0, int(random.gauss(40, 12))) for _ in range(2000)]
        best = c.best_commit(demand, P, spot_share=0.0)["commit"]
        q = c.quantile_rule(demand, P)
        self.assertLessEqual(abs(best - q), 1)


class Sensitivity(unittest.TestCase):
    def test_on_demand_price_drop_shows_regret(self):
        demand = [10] * 12 + [2] * 12
        s = c.sensitivity(demand, P, drops=(0.0, 0.3, 0.6), spot_share=0.0)
        self.assertEqual(s[0]["regret"], 0)
        self.assertTrue(all(row["regret"] >= 0 for row in s))
        self.assertGreater(s[-1]["regret"], 0)  # after a 60% drop the old commitment is too big
        json.dumps(s)


class Performance(unittest.TestCase):
    def test_year_of_hours_over_50_levels_under_one_second(self):
        demand = [int(40 + 20 * math.sin(h / 24 * 2 * math.pi)) for h in range(8760)]
        t = time.perf_counter()
        c.best_commit(demand, P, spot_share=0.3, levels=range(0, 100, 2))
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
