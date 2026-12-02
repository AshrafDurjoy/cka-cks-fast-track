"""Tests for the cardinality estimator. Written before cardinality.py. Status: not run.

Run: python3 -m unittest tools.python.tests.test_cardinality
"""

import time
import unittest

from tools.python import cardinality as c


class Estimate(unittest.TestCase):
    def test_worst_case_is_the_product(self):
        self.assertEqual(c.worst_case({"method": 5, "status": 6, "route": 40}), 1200)

    def test_observed_counts_distinct_combinations(self):
        samples = [{"route": "/a", "code": "200"}, {"route": "/a", "code": "200"}, {"route": "/b", "code": "500"}]
        self.assertEqual(c.observed(samples), 2)
        self.assertEqual(c.distinct_values(samples), {"route": 2, "code": 2})

    def test_flags_unbounded_names_and_big_counts(self):
        flags = c.flag({"user_id": 3, "pod": 400, "code": 6}, max_values=100)
        self.assertEqual(set(flags), {"user_id", "pod"})
        self.assertIn("unbounded", flags["user_id"])

    def test_drop_plan_fits_budget_dropping_fewest_labels(self):
        labels = {"method": 5, "code": 6, "route": 40, "request_id": 100000}
        drop = c.drop_plan(labels, budget=2000)
        self.assertEqual(drop, ["request_id"])
        self.assertLessEqual(c.worst_case({k: v for k, v in labels.items() if k not in drop}), 2000)

    def test_drop_plan_empty_when_already_fits(self):
        self.assertEqual(c.drop_plan({"code": 6}, budget=10), [])


class Performance(unittest.TestCase):
    def test_100k_samples_under_one_second(self):
        samples = [{"route": f"/r{i % 50}", "code": str(200 + i % 5), "pod": f"p{i % 20}"} for i in range(100_000)]
        t = time.perf_counter()
        self.assertEqual(c.observed(samples), 100)  # lcm(50, 5, 20) = 100 distinct combinations
        c.distinct_values(samples)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
