"""Tests for the DORA calculator and golden-path adoption. Written before dora.py and adoption.py.
Status: not run.

Run: python3 platform/metrics/tests/test_dora.py   (stdlib only)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import adoption  # noqa: E402
import dora  # noqa: E402

H = 3600
D = 86400
COMMITS = [{"sha": "a1", "time": 0}, {"sha": "a2", "time": 2 * H}, {"sha": "b1", "time": 3 * D},
           {"sha": "c1", "time": 8 * D}]
DEPLOYS = [{"sha": "a2", "time": 4 * H, "service": "orders"},       # ships a1 and a2
           {"sha": "b1", "time": 3 * D + 6 * H, "service": "orders"},
           {"sha": "c1", "time": 9 * D, "service": "orders"}]
INCIDENTS = [{"start": 3 * D + 7 * H, "end": 3 * D + 9 * H, "deploy_sha": "b1"}]


class Dora(unittest.TestCase):
    def test_deploy_frequency_per_week(self):
        self.assertAlmostEqual(dora.deploy_frequency(DEPLOYS, days=14), 1.5)

    def test_lead_time_counts_every_commit_a_deploy_ships(self):
        # a1 waited 4 h, a2 2 h, b1 6 h, c1 24 h -> median of (2, 4, 6, 24) h = 5 h
        self.assertAlmostEqual(dora.lead_time_p50_s(COMMITS, DEPLOYS), 5 * H)

    def test_change_failure_rate(self):
        self.assertAlmostEqual(dora.change_failure_rate(DEPLOYS, INCIDENTS), 1 / 3)

    def test_time_to_restore(self):
        self.assertEqual(dora.time_to_restore_p50_s(INCIDENTS), 2 * H)

    def test_report_and_band(self):
        r = dora.report(COMMITS, DEPLOYS, INCIDENTS, days=14)
        self.assertEqual(set(r), {"deploys_per_week", "lead_time_p50_h", "change_failure_rate", "restore_p50_h", "band"})
        self.assertIn(r["band"], ("elite", "high", "medium", "low"))

    def test_no_incidents_is_zero_failures(self):
        self.assertEqual(dora.change_failure_rate(DEPLOYS, []), 0.0)
        self.assertIsNone(dora.time_to_restore_p50_s([]))


class Adoption(unittest.TestCase):
    CATALOG = [{"metadata": {"name": "orders", "tags": ["golden-path"]}, "spec": {"owner": "group:payments"}},
               {"metadata": {"name": "legacy", "tags": []}, "spec": {"owner": "group:payments"}},
               {"metadata": {"name": "search", "tags": ["golden-path"]}, "spec": {"owner": "group:search"}}]

    def test_share_on_golden_path(self):
        self.assertAlmostEqual(adoption.share(self.CATALOG), 2 / 3)

    def test_by_team(self):
        self.assertEqual(adoption.by_team(self.CATALOG), {"group:payments": 0.5, "group:search": 1.0})


class Performance(unittest.TestCase):
    def test_100k_events_under_one_second(self):
        commits = [{"sha": f"s{i}", "time": i * 60} for i in range(50_000)]
        deploys = [{"sha": f"s{i}", "time": i * 60 + 600, "service": "x"} for i in range(0, 50_000, 10)]
        incidents = [{"start": i * 60 + 700, "end": i * 60 + 1300, "deploy_sha": f"s{i}"} for i in range(0, 50_000, 500)]
        t = time.perf_counter()
        dora.report(commits, deploys, incidents, days=35)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
