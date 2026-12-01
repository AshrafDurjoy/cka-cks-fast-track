"""Tests for hpa_sim.py: a small simulator of the Horizontal Pod Autoscaler algorithm with stabilization windows and scaling policies. Written before
the code. Status: run on the work Mac with made-up load; never compared with a real HPA.

Sources: the HPA computes desiredReplicas = ceil(currentReplicas * currentMetric / target) every 15 seconds and stays within minReplicas and maxReplicas
(meteorops snippet); the stabilizationWindowSeconds setting makes it consider earlier recommendations before acting, and scale-down should be more
conservative than scale-up (oneuptime snippets); frequent fluctuation is called thrashing or flapping in the documentation (cloudspress snippet).
Pages not opened. From memory, NOT checked: the 10% tolerance, the default scale-down window of 300 seconds and none for scale-up, scale-up taking the
minimum of recommendations in its window and scale-down the maximum, the default policies (scale up by 4 pods or 100% per 15 s, scale down by 100% per
15 s), selectPolicy Max by default, and that the metric is averaged over ready pods.

Run: python3 cka/workloads/11-hpa-flapping/tests/test_hpa_sim.py   (stdlib only)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import hpa_sim as hs  # noqa: E402


def cfg(**kw):
    base = dict(request_cores=0.5, target_util=60, min_replicas=1, max_replicas=20, start_replicas=2)
    base.update(kw)
    return base


def run(demand, seconds=900, **kw):
    return hs.simulate(demand, seconds, **cfg(**kw))


class TestAlgorithm(unittest.TestCase):
    def test_desired_replicas(self):
        self.assertEqual(hs.desired_replicas(4, 90, 60, 1, 20), 6)

    def test_inside_the_tolerance_nothing_changes(self):
        self.assertEqual(hs.desired_replicas(4, 63, 60, 1, 20), 4)
        self.assertEqual(hs.desired_replicas(4, 55, 60, 1, 20), 4)

    def test_clamped_to_min_and_max(self):
        self.assertEqual(hs.desired_replicas(4, 0, 60, 2, 20), 2)
        self.assertEqual(hs.desired_replicas(4, 600, 60, 1, 10), 10)

    def test_rounds_up(self):
        self.assertEqual(hs.desired_replicas(3, 100, 60, 1, 20), 5)          # 3 * 100/60 = 5.0
        self.assertEqual(hs.desired_replicas(3, 101, 60, 1, 20), 6)          # 5.05 rounds up


class TestSimulate(unittest.TestCase):
    def test_constant_load_settles_at_the_needed_replicas(self):
        r = run(lambda t: 2.4, seconds=300)
        self.assertEqual(r["replicas"][-1], 8)                     # 2.4 / (0.5 * 0.6)
        self.assertLessEqual(r["first_time_at"](8), 30)

    def test_scale_up_is_limited_by_the_default_policy(self):
        r = run(lambda t: 2.4, seconds=60)
        self.assertEqual(r["at"](0), 6)                            # 2 + max(4 pods, 100% of 2) in the first step
        self.assertEqual(r["at"](15), 8)

    def test_default_scale_down_waits_for_the_stabilization_window(self):
        r = run(lambda t: 2.4 if t < 60 else 0.6, seconds=600)
        self.assertEqual(r["at"](330), 8)
        self.assertLess(r["at"](390), 8)
        self.assertEqual(r["at"](600), 2)

    def test_a_zero_window_scales_down_at_once(self):
        r = run(lambda t: 2.4 if t < 60 else 0.6, seconds=300, scale_down_window=0)
        self.assertLess(r["at"](90), 8)

    def test_slow_scale_up_policy(self):
        r = run(lambda t: 2.4, seconds=240, scale_up_policies=[("pods", 1, 60)])
        self.assertLessEqual(r["at"](60), 4)
        self.assertEqual(r["at"](239), 6)                          # one pod per minute from 2

    def test_scale_down_disabled(self):
        r = run(lambda t: 2.4 if t < 60 else 0.2, seconds=900, scale_down_select="Disabled")
        self.assertEqual(r["replicas"][-1], 8)

    def test_max_replicas_is_respected(self):
        r = run(lambda t: 50.0, seconds=300, max_replicas=5)
        self.assertEqual(max(r["replicas"]), 5)

    def test_load_inside_tolerance_does_not_move_replicas(self):
        r = run(lambda t: 2.4 * (63 / 60) if t >= 60 else 2.4, seconds=400, start_replicas=8)
        self.assertEqual(set(r["replicas"]), {8})

    def test_requests_are_required(self):
        with self.assertRaises(ValueError):
            hs.simulate(lambda t: 1.0, 60, **cfg(request_cores=0))

    def test_bad_config(self):
        for bad in (dict(target_util=0), dict(min_replicas=0), dict(max_replicas=0), dict(start_replicas=0)):
            with self.assertRaises(ValueError):
                hs.simulate(lambda t: 1.0, 60, **cfg(**bad))


class TestFlapping(unittest.TestCase):
    def osc(self, t):
        return 2.4 if (t // 60) % 2 == 0 else 1.0

    def test_flaps_counts_direction_reversals(self):
        self.assertEqual(hs.flaps([2, 4, 4, 2, 2, 4]), 2)
        self.assertEqual(hs.flaps([1, 2, 3, 4]), 0)
        self.assertEqual(hs.flaps([5]), 0)

    def test_default_windows_hold_replicas_steady_under_a_wobbling_load(self):
        r = run(self.osc, seconds=1800)
        self.assertLessEqual(r["flaps"], 2)

    def test_no_scale_down_window_flaps_every_cycle(self):
        r = run(self.osc, seconds=1800, scale_down_window=0)
        self.assertGreaterEqual(r["flaps"], 8)

    def test_a_longer_window_never_flaps_more_than_a_shorter_one(self):
        a = run(self.osc, seconds=1800, scale_down_window=0)["flaps"]
        b = run(self.osc, seconds=1800, scale_down_window=120)["flaps"]
        c = run(self.osc, seconds=1800, scale_down_window=300)["flaps"]
        self.assertGreaterEqual(a, b)
        self.assertGreaterEqual(b, c)

    def test_the_price_of_a_long_window_is_extra_replica_time(self):
        short = run(self.osc, seconds=1800, scale_down_window=0)["replica_seconds"]
        long = run(self.osc, seconds=1800, scale_down_window=300)["replica_seconds"]
        self.assertGreater(long, short)


class TestReport(unittest.TestCase):
    def test_report_compares_windows_and_advises(self):
        t = hs.report(lambda t: 2.4 if (t // 60) % 2 == 0 else 1.0, 1800, **cfg())
        self.assertIn("scale-down window 0 s", t)
        self.assertIn("scale-down window 300 s", t)
        self.assertIn("flaps", t)
        self.assertIn("replica-hours", t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_a_day_simulates_under_a_second(self):
        t = time.time()
        run(lambda s: 2.0 + (s % 600) / 600, seconds=86400)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
