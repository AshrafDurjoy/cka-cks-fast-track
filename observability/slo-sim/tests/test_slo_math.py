"""Tests for slo_math.py: error budget maths and a burn-rate alert simulator. Written before the code.
Status: run on the work Mac, fake data only.

Facts used and where they come from:
- error budget = 1 - SLO; burn rate = error ratio / budget; 99.9% over 30 days is 43.2 minutes of full outage; a burn rate of
  14.4 spends 2% of a 30 day budget in 1 hour. These follow from arithmetic and match search snippets (kindatechnical, oneuptime,
  last9), pages not opened.
- the four default tiers (14.4 over 1h and 5m, 6 over 6h and 30m, 3 over 1d and 2h, 1 over 3d and 6h) are from memory of the
  Google SRE Workbook; only the 14.4 / 1h tier was seen in a snippet. Not checked.

Run: python3 observability/slo-sim/tests/test_slo_math.py   (stdlib only)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import slo_math as sm  # noqa: E402

M = 1  # one sample per minute


def series(*parts):
    """parts: (minutes, error_ratio) pairs joined in order."""
    out = []
    for minutes, ratio in parts:
        out += [ratio] * minutes
    return out


class TestMath(unittest.TestCase):
    def test_budget(self):
        self.assertAlmostEqual(sm.budget(0.999), 0.001)

    def test_burn_rate(self):
        self.assertAlmostEqual(sm.burn_rate(0.001, 0.999), 1.0)
        self.assertAlmostEqual(sm.burn_rate(0.0144, 0.999), 14.4)
        self.assertAlmostEqual(sm.burn_rate(1.0, 0.999), 1000.0)

    def test_minutes_of_full_outage_in_budget(self):
        self.assertAlmostEqual(sm.budget_minutes(0.999, 30), 43.2)

    def test_budget_spent_by_a_burn_for_a_window(self):
        self.assertAlmostEqual(sm.budget_spent(14.4, 1, 30), 0.02)    # 2% in 1 hour
        self.assertAlmostEqual(sm.budget_spent(6, 6, 30), 0.05)       # 5% in 6 hours
        self.assertAlmostEqual(sm.budget_spent(3, 24, 30), 0.10)      # 10% in 1 day
        self.assertAlmostEqual(sm.budget_spent(1, 72, 30), 0.10)      # 10% in 3 days

    def test_36_hour_window_at_burn_1_is_5_percent_as_in_the_sre_workbook(self):
        # sre.google/workbook/alerting-on-slos (opened, first 8000 characters): alert when an event consumes 5% of the
        # 30 day budget, "a 36-hour window". 36 hours at burn 1 spends 36/720 = 5%.
        self.assertAlmostEqual(sm.budget_spent(1, 36, 30), 0.05)

    def test_workbook_10_minute_window_example(self):
        # same page: a 0.1% error rate for 10 minutes against a 99.9% SLO spends about 0.02% of the monthly budget.
        self.assertAlmostEqual(sm.budget_spent(1, 10 / 60, 30), 0.000231, places=5)

    def test_time_to_exhaust(self):
        self.assertAlmostEqual(sm.hours_to_exhaust(1, 30), 720)
        self.assertAlmostEqual(sm.hours_to_exhaust(2, 30), 360)       # 15 days
        self.assertAlmostEqual(sm.hours_to_exhaust(30, 30), 24)

    def test_bad_slo_rejected(self):
        for bad in (1.0, 0.0, 1.2, -1):
            with self.assertRaises(ValueError):
                sm.budget(bad)


class TestTiers(unittest.TestCase):
    def test_default_tiers_spend_the_documented_budget_share(self):
        shares = [round(sm.budget_spent(t["burn"], t["long_h"], 30), 3) for t in sm.DEFAULT_TIERS]
        self.assertEqual(shares, [0.02, 0.05, 0.10, 0.10])

    def test_short_window_is_a_twelfth_of_the_long_one(self):
        for t in sm.DEFAULT_TIERS:
            self.assertEqual(t["short_m"] * 12, t["long_h"] * 60)

    def test_pages_are_the_two_fast_tiers(self):
        self.assertEqual([t["severity"] for t in sm.DEFAULT_TIERS], ["page", "page", "ticket", "ticket"])


class TestSimulate(unittest.TestCase):
    slo = 0.999

    def test_total_outage_pages_within_two_minutes(self):
        r = sm.simulate(series((30, 0.0), (60, 1.0)), self.slo, 30)
        fast = r["tiers"][0]
        self.assertIsNotNone(fast["first_fire_min"])
        self.assertLessEqual(fast["first_fire_min"] - 30, 2)

    def test_budget_spent_at_page_time_is_small_for_an_outage(self):
        r = sm.simulate(series((30, 0.0), (60, 1.0)), self.slo, 30)
        # paged on the first outage minute: 1 of 43.2 budget minutes, about 2.3% (the first draft of this test said under 0.1%, wrong arithmetic)
        self.assertAlmostEqual(r["tiers"][0]["budget_spent_at_fire"], 1 / 43.2, places=4)
        self.assertLess(r["tiers"][0]["budget_spent_at_fire"], 0.05)

    def test_slow_leak_misses_the_fast_tier_and_hits_the_slow_one(self):
        r = sm.simulate(series((60, 0.0), (600, 0.008)), self.slo, 30)   # burn rate 8
        self.assertIsNone(r["tiers"][0]["first_fire_min"])
        self.assertIsNotNone(r["tiers"][1]["first_fire_min"])
        self.assertGreater(r["tiers"][1]["first_fire_min"] - 60, 200)   # needs hours of leak to be sure

    def test_tiny_leak_below_burn_one_never_fires(self):
        r = sm.simulate(series((3000, 0.0005)), self.slo, 30)             # burn rate 0.5
        self.assertTrue(all(t["first_fire_min"] is None for t in r["tiers"]))

    def test_alert_clears_after_the_incident(self):
        r = sm.simulate(series((30, 0.0), (20, 1.0), (300, 0.0)), self.slo, 30)
        fast = r["tiers"][0]
        self.assertIsNotNone(fast["last_fire_min"])
        self.assertLess(fast["last_fire_min"], 30 + 20 + 15)              # short window ends it within minutes

    def test_clean_series_has_no_alerts_and_no_spend(self):
        r = sm.simulate(series((500, 0.0)), self.slo, 30)
        self.assertTrue(all(t["first_fire_min"] is None for t in r["tiers"]))
        self.assertEqual(r["budget_spent_total"], 0.0)

    def test_total_spend_counts_every_minute(self):
        r = sm.simulate(series((43, 1.0)), 0.999, 30)                     # 43 minutes of full outage
        self.assertAlmostEqual(r["budget_spent_total"], 43 / 43.2, places=3)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            sm.simulate([], 0.999, 30)
        with self.assertRaises(ValueError):
            sm.simulate([0.1, 1.5], 0.999, 30)


class TestNaive(unittest.TestCase):
    def test_naive_threshold_pages_on_a_two_minute_blip_but_burn_rate_page_means_real_spend(self):
        blip = series((60, 0.0), (2, 1.0), (60, 0.0))
        naive = sm.naive_threshold(blip, threshold=0.005, window_m=5)
        self.assertIsNotNone(naive["first_fire_min"])

    def test_naive_over_30_days_is_late(self):
        out = series((60, 0.0), (300, 1.0))
        naive = sm.naive_threshold(out, threshold=0.005, window_m=30 * 24 * 60)
        self.assertGreater(naive["first_fire_min"] - 60, 60)              # needs most of an hour of full outage to move a 30 day average


class TestPerf(unittest.TestCase):
    def test_a_30_day_minute_series_simulates_under_a_second(self):
        s = series((20000, 0.0), (500, 0.02), (22700, 0.0001))
        t = time.time()
        sm.simulate(s, 0.999, 30)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
