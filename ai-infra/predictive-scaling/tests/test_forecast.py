"""Tests for lead time and predictive scaling. Written before lead_time.py and forecast.py. Status: not run.

Run: python3 ai-infra/predictive-scaling/tests/test_forecast.py   (stdlib only)
"""

import math
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import forecast as f  # noqa: E402
import lead_time as lt  # noqa: E402

WEEK = 168


def weekly(weeks=3, base=20, spike=80, spike_hours=range(9, 12)):
    """Requests per second each hour: a weekday morning spike, quiet otherwise."""
    out = []
    for h in range(weeks * WEEK):
        day, hour = divmod(h % WEEK, 24)
        out.append(spike if day < 5 and hour in spike_hours else base)
    return out


class LeadTime(unittest.TestCase):
    def test_sum_of_stages(self):
        s = lt.stages(provision_s=90, bootstrap_s=45, image_gb=15, pull_gbps=0.5, weights_gb=140, load_gbps=1.0, warmup_s=30)
        self.assertAlmostEqual(lt.total(s), 90 + 45 + 30 + 140 + 30)

    def test_warm_node_skips_provision_and_pull(self):
        cold = lt.total(lt.stages(90, 45, 15, 0.5, 140, 1.0, 30))
        warm = lt.total(lt.stages(90, 45, 15, 0.5, 140, 1.0, 30, warm_node=True, image_cached=True))
        self.assertAlmostEqual(cold - warm, 90 + 45 + 30)

    def test_hours_of_lead_rounds_up(self):
        self.assertEqual(lt.lead_hours(335), 1)
        self.assertEqual(lt.lead_hours(3601), 2)


class Forecast(unittest.TestCase):
    def test_seasonal_naive_uses_last_week_same_hour(self):
        hist = weekly(2)
        self.assertEqual(f.seasonal_naive(hist, t=len(hist)), hist[len(hist) - WEEK])

    def test_predictive_has_capacity_at_the_spike_and_reactive_does_not(self):
        demand = weekly(3)
        per_replica = 10
        pred = f.plan_predictive(demand, per_replica=per_replica, lead_h=1, headroom=0.2, warmup_weeks=1)
        reac = f.plan_reactive(demand, per_replica=per_replica, lead_h=1, headroom=0.2)
        spike_hour = 2 * WEEK + 9  # Monday 09:00 of week 3
        need = math.ceil(demand[spike_hour] / per_replica)
        self.assertGreaterEqual(pred[spike_hour], need)
        self.assertLess(reac[spike_hour], need)

    def test_shortfall_and_waste(self):
        demand, per = weekly(3), 10
        pred = f.plan_predictive(demand, per, 1, 0.2, 1)
        reac = f.plan_reactive(demand, per, 1, 0.2)
        sp, sr = f.score(demand, pred, per, start=WEEK), f.score(demand, reac, per, start=WEEK)
        self.assertEqual(sp["short_hours"], 0)
        self.assertGreater(sr["short_hours"], 0)
        self.assertGreaterEqual(sp["replica_hours"], sr["replica_hours"] * 0.9)


class Performance(unittest.TestCase):
    def test_a_year_hourly_under_one_second(self):
        demand = weekly(52)
        t = time.perf_counter()
        f.plan_predictive(demand, 10, 1, 0.2, 1)
        f.plan_reactive(demand, 10, 1, 0.2)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
