"""Unit tests for vpa_sim.py (B95). Written first.

Model facts come from reading kubernetes/autoscaler master on 2026-12-01
(a snapshot, so it can change). Nothing here ran against a real VPA.
"""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import vpa_sim as v  # noqa: E402


class TestConstants(unittest.TestCase):
    def test_source_constants(self):
        self.assertEqual(v.SAFETY_MARGIN, 0.15)
        self.assertEqual(v.MIN_CPU_MILLI, 25)
        self.assertEqual(v.MIN_MEM_BYTES, 250 * 1000 * 1000)
        self.assertEqual((v.P_LOWER, v.P_TARGET, v.P_UPPER), (0.50, 0.90, 0.95))
        self.assertEqual(v.HALF_LIFE_HOURS, 24)


class TestPercentile(unittest.TestCase):
    def test_empty_is_zero(self):
        self.assertEqual(v.weighted_percentile([], 0.9), 0.0)

    def test_equal_weights(self):
        samples = [(float(i), 1.0) for i in range(1, 101)]
        self.assertAlmostEqual(v.weighted_percentile(samples, 0.9), 90.0, delta=1.0)

    def test_recent_weighs_more(self):
        old = [(100.0, v.decay_weight(48))] * 50
        new = [(500.0, v.decay_weight(0))] * 50
        self.assertGreater(v.weighted_percentile(old + new, 0.5), 100.0)


class TestDecay(unittest.TestCase):
    def test_half_life(self):
        self.assertAlmostEqual(v.decay_weight(24), 0.5)
        self.assertAlmostEqual(v.decay_weight(48), 0.25)
        self.assertAlmostEqual(v.decay_weight(0), 1.0)


class TestConfidence(unittest.TestCase):
    def test_upper_bound_multiplier(self):
        # 1 + 1/confidence: about 3 at 12h, 2 at 24h (confidence = days)
        self.assertAlmostEqual(v.upper_multiplier(0.5), 3.0)
        self.assertAlmostEqual(v.upper_multiplier(1.0), 2.0)

    def test_lower_bound_multiplier_rises_toward_one_with_data(self):
        # (1 + 0.001/confidence) ** -2: tiny with little data, near 1 with lots
        self.assertGreater(v.lower_multiplier(0.5), v.lower_multiplier(0.0001))
        self.assertAlmostEqual(v.lower_multiplier(1000), 1.0, places=3)


class TestRecommend(unittest.TestCase):
    def test_steady_cpu(self):
        cpu = [(200.0, 1.0)] * 500
        r = v.recommend(cpu, [], history_days=8)
        self.assertAlmostEqual(r["cpu_target_milli"], 200 * 1.15, delta=15)

    def test_minimums(self):
        r = v.recommend([(1.0, 1.0)] * 10, [1.0], history_days=8)
        self.assertGreaterEqual(r["cpu_target_milli"], 25)
        self.assertGreaterEqual(r["mem_target_bytes"], 250 * 1000 * 1000)

    def test_bounds_order(self):
        cpu = [(float(i % 300 + 50), 1.0) for i in range(1000)]
        r = v.recommend(cpu, [3e8, 4e8, 5e8], history_days=3)
        self.assertLessEqual(r["cpu_lower_milli"], r["cpu_target_milli"])
        self.assertLessEqual(r["cpu_target_milli"], r["cpu_upper_milli"])

    def test_short_history_widens_upper(self):
        cpu = [(200.0, 1.0)] * 200
        short = v.recommend(cpu, [], history_days=0.5)
        long_ = v.recommend(cpu, [], history_days=8)
        self.assertGreater(short["cpu_upper_milli"], long_["cpu_upper_milli"])

    def test_memory_uses_daily_peaks_max_8(self):
        peaks = [1e8] * 20 + [9e8]
        r = v.recommend([], peaks, history_days=8)
        self.assertGreaterEqual(r["mem_target_bytes"], 9e8 * 0.9)


class TestOOM(unittest.TestCase):
    def test_oom_sample_formula(self):
        # max(max(request, peak) + 100MiB, 1.2 * max(request, peak))
        mib = 1024 * 1024
        self.assertEqual(v.oom_sample(200 * mib, 150 * mib), 300 * mib)
        self.assertEqual(v.oom_sample(2000 * mib, 100 * mib), 2400 * mib)


class TestPodMinimum(unittest.TestCase):
    def test_minimum_shared_across_containers(self):
        out = v.apply_pod_minimum([{"cpu": 10, "mem": 1e8}, {"cpu": 10, "mem": 1e8}])
        self.assertGreaterEqual(sum(c["cpu"] for c in out), 25)
        self.assertGreaterEqual(sum(c["mem"] for c in out), 250 * 1000 * 1000)

    def test_large_pod_unchanged(self):
        pods = [{"cpu": 500, "mem": 1e9}]
        self.assertEqual(v.apply_pod_minimum(pods), pods)


class TestSpeed(unittest.TestCase):
    def test_100k_samples_under_2s(self):
        cpu = [(float(i % 900 + 10), v.decay_weight(i / 1000)) for i in range(100000)]
        t = time.time()
        v.recommend(cpu, [4e8] * 8, history_days=8)
        self.assertLess(time.time() - t, 2.0)


if __name__ == "__main__":
    unittest.main()
