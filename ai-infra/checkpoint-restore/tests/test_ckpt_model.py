#!/usr/bin/env python3
"""Unit tests for checkpoint/restore estimator - written first (TDD)."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestCkptModel(unittest.TestCase):
    """Test ckpt_model.py estimator."""

    @classmethod
    def setUpClass(cls):
        # Import after path setup
        import ckpt_model

        cls.m = ckpt_model

    # --- checkpoint_size ---
    def test_checkpoint_size_basic(self):
        """GPU memory minus KV cache is the checkpoint size."""
        # 16 GB total, 4 GB KV cache
        result = self.m.checkpoint_size(gpu_mem_gb=16.0, kv_cache_gb=4.0)
        self.assertAlmostEqual(result, 12.0, places=2)

    def test_checkpoint_size_zero_kv(self):
        """With no KV cache, full GPU memory is checkpoint."""
        result = self.m.checkpoint_size(gpu_mem_gb=24.0, kv_cache_gb=0.0)
        self.assertAlmostEqual(result, 24.0, places=2)

    def test_checkpoint_size_large_kv(self):
        """Large KV cache reduces checkpoint dramatically."""
        # 80 GB total, 60 GB KV cache (long context)
        result = self.m.checkpoint_size(gpu_mem_gb=80.0, kv_cache_gb=60.0)
        self.assertAlmostEqual(result, 20.0, places=2)

    def test_checkpoint_size_negative_raises(self):
        """Cannot have more KV cache than GPU memory."""
        with self.assertRaises(ValueError):
            self.m.checkpoint_size(gpu_mem_gb=16.0, kv_cache_gb=20.0)

    # --- restore_time ---
    def test_restore_time_basic(self):
        """Restore time is size / bandwidth with overhead."""
        # 12 GB at 6 GB/s with 1.2x overhead = 2.4s
        result = self.m.restore_time(
            checkpoint_gb=12.0, bandwidth_gbps=6.0, overhead_factor=1.2
        )
        self.assertAlmostEqual(result, 2.4, places=2)

    def test_restore_time_fast_nvme(self):
        """Fast NVMe with parallel streams."""
        # 20 GB at 25 GB/s (striped NVMe) with 1.1x overhead
        result = self.m.restore_time(
            checkpoint_gb=20.0, bandwidth_gbps=25.0, overhead_factor=1.1
        )
        self.assertAlmostEqual(result, 0.88, places=2)

    def test_restore_time_slow_network(self):
        """Slower network storage."""
        # 20 GB at 1 GB/s with 1.3x overhead
        result = self.m.restore_time(
            checkpoint_gb=20.0, bandwidth_gbps=1.0, overhead_factor=1.3
        )
        self.assertAlmostEqual(result, 26.0, places=1)

    def test_restore_time_zero_bandwidth_raises(self):
        """Zero bandwidth is invalid."""
        with self.assertRaises(ValueError):
            self.m.restore_time(checkpoint_gb=12.0, bandwidth_gbps=0.0)

    # --- cold_start_time ---
    def test_cold_start_basic(self):
        """Cold start = pull + load."""
        # 30 GB image at 500 MB/s pull + 60s load
        result = self.m.cold_start_time(
            image_gb=30.0, pull_bandwidth_mbps=500.0, load_time_s=60.0
        )
        # 30 * 1024 / 500 + 60 = 61.44 + 60 = 121.44
        self.assertAlmostEqual(result, 121.44, places=0)

    def test_cold_start_fast_cache(self):
        """Cached image, only load time."""
        result = self.m.cold_start_time(
            image_gb=0.0, pull_bandwidth_mbps=500.0, load_time_s=45.0
        )
        self.assertAlmostEqual(result, 45.0, places=1)

    def test_cold_start_large_image(self):
        """Large image dominates."""
        # 100 GB at 100 MB/s + 120s load = 1024s + 120s = 1144s
        result = self.m.cold_start_time(
            image_gb=100.0, pull_bandwidth_mbps=100.0, load_time_s=120.0
        )
        self.assertAlmostEqual(result, 1144.0, places=0)

    # --- breakeven_replicas ---
    def test_breakeven_replicas_restore_faster(self):
        """When restore < cold start, break-even is at 1 or 2."""
        # restore 5s, cold start 300s, checkpoint overhead 10s
        result = self.m.breakeven_replicas(
            restore_time_s=5.0, cold_start_s=300.0, checkpoint_overhead_s=10.0
        )
        # With checkpoint: 10 + 5*N
        # Without: 300*N
        # 10 + 5N < 300N => 10 < 295N => N > 0.034 => ceil(0.034) + 1 = 2
        self.assertEqual(result, 2)

    def test_breakeven_replicas_many(self):
        """When checkpoint overhead is high, need more replicas."""
        # restore 30s, cold start 60s, checkpoint overhead 300s
        result = self.m.breakeven_replicas(
            restore_time_s=30.0, cold_start_s=60.0, checkpoint_overhead_s=300.0
        )
        # 300 + 30N < 60N => 300 < 30N => N > 10
        self.assertEqual(result, 11)

    def test_breakeven_replicas_restore_slower_than_cold(self):
        """When restore > cold start, never worth it."""
        result = self.m.breakeven_replicas(
            restore_time_s=400.0, cold_start_s=300.0, checkpoint_overhead_s=10.0
        )
        # restore > cold start, so checkpoint never wins
        self.assertIsNone(result)

    # --- estimate_from_metrics ---
    def test_estimate_from_metrics_vllm(self):
        """Parse vLLM metrics fixture."""
        metrics = self._load_fixture("vllm_metrics.txt")
        result = self.m.estimate_from_metrics(metrics, engine="vllm")
        self.assertIn("gpu_mem_gb", result)
        self.assertIn("kv_cache_gb", result)
        self.assertIn("checkpoint_gb", result)
        self.assertGreater(result["gpu_mem_gb"], 0)

    def test_estimate_from_metrics_sglang(self):
        """Parse SGLang metrics fixture."""
        metrics = self._load_fixture("sglang_metrics.txt")
        result = self.m.estimate_from_metrics(metrics, engine="sglang")
        self.assertIn("checkpoint_gb", result)

    def test_estimate_from_metrics_unknown_engine(self):
        """Unknown engine raises."""
        with self.assertRaises(ValueError):
            self.m.estimate_from_metrics("some metrics", engine="unknown")

    # --- compare scenarios ---
    def test_compare_scenarios(self):
        """Compare cold start vs restore."""
        result = self.m.compare_scenarios(
            checkpoint_gb=12.0,
            restore_bandwidth_gbps=6.0,
            image_gb=30.0,
            pull_bandwidth_mbps=500.0,
            load_time_s=60.0,
            checkpoint_overhead_s=10.0,
        )
        self.assertIn("cold_start_s", result)
        self.assertIn("restore_s", result)
        self.assertIn("speedup", result)
        self.assertIn("breakeven_replicas", result)
        self.assertGreater(result["speedup"], 1.0)

    # --- helpers ---
    def _load_fixture(self, name):
        path = Path(__file__).parent / "fixtures" / name
        return path.read_text()


class TestCkptModelEdgeCases(unittest.TestCase):
    """Edge case tests."""

    @classmethod
    def setUpClass(cls):
        import ckpt_model

        cls.m = ckpt_model

    def test_checkpoint_size_exact_equal(self):
        """GPU mem equals KV cache gives zero checkpoint."""
        result = self.m.checkpoint_size(gpu_mem_gb=16.0, kv_cache_gb=16.0)
        self.assertAlmostEqual(result, 0.0, places=2)

    def test_restore_time_tiny_checkpoint(self):
        """Tiny checkpoint still has overhead."""
        result = self.m.restore_time(
            checkpoint_gb=0.001, bandwidth_gbps=10.0, overhead_factor=1.5
        )
        self.assertGreater(result, 0)

    def test_cold_start_zero_load(self):
        """Zero load time (pre-warmed)."""
        # 10 GB at 1000 MB/s = 10.24s
        result = self.m.cold_start_time(
            image_gb=10.0, pull_bandwidth_mbps=1000.0, load_time_s=0.0
        )
        self.assertAlmostEqual(result, 10.24, places=1)


if __name__ == "__main__":
    unittest.main()
