"""Tests for the LLM serving sizing calculator. Written before sizing.py. Status: not run.
Numbers are teaching approximations, not vendor figures.

Run: python3 -m unittest tools.python.tests.test_sizing
"""

import time
import unittest

from tools.python import sizing as sz

LLAMA70 = sz.Model(params_b=70, layers=80, kv_heads=8, head_dim=128)
H100 = sz.GPU(memory_gb=80, bandwidth_tbs=3.35)


class Memory(unittest.TestCase):
    def test_weights(self):
        self.assertAlmostEqual(sz.weights_gb(LLAMA70, "fp16"), 140)
        self.assertAlmostEqual(sz.weights_gb(LLAMA70, "fp8"), 70)
        self.assertAlmostEqual(sz.weights_gb(LLAMA70, "int4"), 35)

    def test_kv_cache_per_token_with_gqa(self):
        # 2 (K and V) x 80 layers x 8 KV heads x 128 dims x 2 bytes = 327,680 bytes
        self.assertEqual(sz.kv_bytes_per_token(LLAMA70, "fp16"), 327_680)

    def test_kv_per_request(self):
        self.assertAlmostEqual(sz.kv_gb_per_request(LLAMA70, 4096, "fp16"), 327_680 * 4096 / 1e9, places=6)

    def test_concurrency_on_two_gpus(self):
        n = sz.max_concurrent(LLAMA70, H100, gpus=2, context=4096, weight_dtype="fp8", kv_dtype="fp16")
        # usable 2*80*0.9 = 144 GB, minus 70 GB weights = 74 GB, / 1.342 GB per request = 55
        self.assertEqual(n, 55)

    def test_does_not_fit(self):
        self.assertEqual(sz.max_concurrent(LLAMA70, H100, gpus=1, context=4096, weight_dtype="fp16", kv_dtype="fp16"), 0)


class Speed(unittest.TestCase):
    def test_decode_is_memory_bound(self):
        # each token reads all weights once: 70e9 B / (2 GPUs x 3.35e12 B/s x 0.6) = 17.4 ms, about 57 tokens/s
        tps = sz.decode_tokens_per_s(LLAMA70, H100, gpus=2, weight_dtype="fp8")
        self.assertAlmostEqual(tps, 57.4, delta=0.5)

    def test_plan_meets_both_targets(self):
        p = sz.plan(LLAMA70, H100, decode_tps=40, concurrent=32, context=4096)
        self.assertGreaterEqual(p["decode_tps"], 40)
        self.assertGreaterEqual(p["concurrent"], 32)
        self.assertIn(p["gpus"], (2, 4, 8))  # tensor parallel sizes are powers of two

    def test_plan_impossible_says_so(self):
        p = sz.plan(LLAMA70, H100, decode_tps=10_000, concurrent=1, context=4096)
        self.assertIsNone(p)


class Performance(unittest.TestCase):
    def test_ten_thousand_plans_under_a_second(self):
        t = time.perf_counter()
        for i in range(10_000):
            sz.plan(LLAMA70, H100, decode_tps=20 + i % 40, concurrent=1 + i % 64, context=2048 + (i % 4) * 1024)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
