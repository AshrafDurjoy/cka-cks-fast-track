"""Tests for rightsize.py: turn observed container usage into request and limit recommendations, with risks and savings. Written before the
code. Status: run on the work Mac with made-up usage; never run on real metrics.

Policy used by default (from search snippets, pages not opened, so not checked): requests follow normal use (zesty.co: p50 to p75) with
headroom; limits are the peak ceiling (p95 to p99); for latency-sensitive services leave the CPU limit off or well above the request to avoid
CFS throttling, and give memory a limit equal to its request so an OOM kill is predictable (meteorops). Memory cannot be compressed, so the
memory recommendation follows the observed maximum, not a percentile. Cast.ai's 2026 report figures (8% average CPU use, 69% CPU
overprovisioning) are quoted in the README only as snippets.

Run: python3 finops/rightsizing/tests/test_rightsize.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import rightsize as rs  # noqa: E402

MI = 1024 ** 2
GI = 1024 ** 3


def c(name="api", ns="shop", cpu=(0.05, 0.12, 0.20, 0.30), mem=(100 * MI, 140 * MI, 170 * MI), req=None, lim=None, days=14, ooms=0, replicas=3):
    return {"namespace": ns, "workload": name, "container": "app", "replicas": replicas, "window_days": days, "oom_kills": ooms,
            "cpu": dict(zip(("p50", "p95", "p99", "max"), cpu)), "memory": dict(zip(("p50", "p95", "max"), mem)),
            "requests": req or {"cpu": 1.0, "memory": 1 * GI}, "limits": lim if lim is not None else {"cpu": 2.0, "memory": 2 * GI}}


class TestQos(unittest.TestCase):
    def test_guaranteed(self):
        self.assertEqual(rs.qos({"cpu": 1, "memory": GI}, {"cpu": 1, "memory": GI}), "Guaranteed")

    def test_burstable(self):
        self.assertEqual(rs.qos({"cpu": 1, "memory": GI}, {"cpu": 2, "memory": GI}), "Burstable")
        self.assertEqual(rs.qos({"cpu": 1}, {}), "Burstable")

    def test_best_effort(self):
        self.assertEqual(rs.qos({}, {}), "BestEffort")

    def test_limits_only_counts_as_requests_equal_limits(self):
        self.assertEqual(rs.qos({}, {"cpu": 1, "memory": GI}), "Guaranteed")


class TestRecommend(unittest.TestCase):
    def test_cpu_request_follows_p75_like_use_with_headroom(self):
        r = rs.recommend(c())
        self.assertAlmostEqual(r["cpu_request"], 0.12 * 1.1, delta=0.02)   # p95 stands in for the p75 to p95 band in this input

    def test_cpu_request_never_below_the_minimum(self):
        r = rs.recommend(c(cpu=(0.0005, 0.001, 0.002, 0.003)))
        self.assertEqual(r["cpu_request"], rs.MIN_CPU)

    def test_memory_follows_the_observed_maximum_with_headroom(self):
        r = rs.recommend(c())
        self.assertAlmostEqual(r["memory_request"], 170 * MI * 1.2, delta=8 * MI)   # rounded up to a multiple of 8 Mi

    def test_memory_limit_equals_memory_request(self):
        r = rs.recommend(c())
        self.assertEqual(r["memory_limit"], r["memory_request"])

    def test_cpu_limit_off_by_default(self):
        self.assertIsNone(rs.recommend(c())["cpu_limit"])

    def test_cpu_limit_policy_multiple(self):
        r = rs.recommend(c(), cpu_limit="multiple", cpu_limit_factor=3)
        self.assertAlmostEqual(r["cpu_limit"], max(0.30, r["cpu_request"]) * 3, delta=0.02)
        self.assertGreaterEqual(r["cpu_limit"], 0.30)   # never below the observed max

    def test_rounding_is_friendly(self):
        r = rs.recommend(c())
        self.assertEqual(r["cpu_request_m"] % 10, 0)
        self.assertEqual(r["memory_request_mi"] % 8, 0)


class TestRisks(unittest.TestCase):
    def test_overprovisioned(self):
        r = rs.recommend(c())
        self.assertTrue(any("over-provisioned" in x for x in r["findings"]))
        self.assertGreater(r["cpu_waste_ratio"], 5)

    def test_memory_limit_below_observed_max_is_an_oom_risk(self):
        r = rs.recommend(c(mem=(100 * MI, 140 * MI, 210 * MI), lim={"cpu": 2.0, "memory": 220 * MI}, req={"cpu": 0.2, "memory": 200 * MI}))
        self.assertTrue(any("OOM" in x for x in r["findings"]))

    def test_cpu_limit_below_p99_is_a_throttling_risk(self):
        r = rs.recommend(c(lim={"cpu": 0.15, "memory": 2 * GI}))
        self.assertTrue(any("throttl" in x for x in r["findings"]))

    def test_oom_kills_mean_the_maximum_understates_the_need(self):
        r = rs.recommend(c(ooms=4, mem=(100 * MI, 140 * MI, 512 * MI), lim={"cpu": 2.0, "memory": 512 * MI}))
        self.assertTrue(any("understates" in x for x in r["findings"]))
        self.assertGreater(r["memory_request"], 512 * MI * 1.2 - 1)    # asks for more than the limit it hit, not less

    def test_short_window_is_low_confidence(self):
        r = rs.recommend(c(days=2))
        self.assertEqual(r["confidence"], "low")
        self.assertEqual(rs.recommend(c(days=14))["confidence"], "ok")

    def test_spiky_cpu_is_flagged(self):
        r = rs.recommend(c(cpu=(0.01, 0.05, 0.9, 1.5)))
        self.assertTrue(any("spiky" in x for x in r["findings"]))

    def test_right_sized_container_has_no_waste_finding(self):
        r = rs.recommend(c(req={"cpu": 0.14, "memory": 210 * MI}, lim={"cpu": 0.5, "memory": 210 * MI}))
        self.assertFalse(any("over-provisioned" in x for x in r["findings"]))


class TestFleet(unittest.TestCase):
    def test_totals_use_replicas(self):
        f = rs.fleet([c(replicas=3), c(name="web", replicas=2)])
        cur_cpu = 3 * 1.0 + 2 * 1.0
        self.assertAlmostEqual(f["current_cpu"], cur_cpu)
        self.assertLess(f["recommended_cpu"], f["current_cpu"])
        self.assertGreater(f["freed_cpu"], 0)

    def test_nodes_freed_uses_node_size(self):
        f = rs.fleet([c(replicas=10)], node_cpu=4.0, node_memory=16 * GI)
        self.assertGreaterEqual(f["nodes_freed"], 1)

    def test_money_only_when_prices_are_given(self):
        self.assertIsNone(rs.fleet([c()])["monthly_saving"])
        f = rs.fleet([c()], price_cpu_hour=0.03, price_gib_hour=0.004)
        self.assertGreater(f["monthly_saving"], 0)

    def test_empty(self):
        self.assertEqual(rs.fleet([])["current_cpu"], 0)


class TestInput(unittest.TestCase):
    def test_load_validates(self):
        good = json.dumps([c()])
        self.assertEqual(len(rs.load(good)), 1)
        for bad in ("nope", "{}", json.dumps([{"workload": "x"}]), json.dumps([dict(c(), cpu={"p50": -1, "p95": 1, "p99": 1, "max": 1})])):
            with self.assertRaises(ValueError):
                rs.load(bad)

    def test_percentiles_must_not_decrease(self):
        with self.assertRaises(ValueError):
            rs.load(json.dumps([dict(c(), cpu={"p50": 0.5, "p95": 0.1, "p99": 0.2, "max": 0.3})]))


class TestReport(unittest.TestCase):
    def test_report_lists_workloads_and_a_manifest_snippet(self):
        t = rs.report([c(), c(name="web")])
        self.assertIn("shop/api", t)
        self.assertIn("cpu:", t)
        self.assertIn("memory:", t)
        self.assertIn("Recommendations are a starting point", t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_20000_containers_under_a_second(self):
        data = [c(name=f"w{i}", ns=f"n{i % 50}") for i in range(20000)]
        t = time.time()
        rs.fleet(data)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
