"""Tests for bench (serving benchmark maths and stream parsing). Written before bench.py. Status: not run."""

import unittest

from tools.python import bench


class Percentile(unittest.TestCase):
    def test_median_of_odd_list(self):
        self.assertEqual(bench.percentile([3, 1, 2], 50), 2)

    def test_p95_uses_linear_interpolation(self):
        values = list(range(1, 101))  # 1..100
        self.assertAlmostEqual(bench.percentile(values, 95), 95.05)

    def test_single_value(self):
        self.assertEqual(bench.percentile([7.0], 95), 7.0)

    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            bench.percentile([], 50)


class StreamParsing(unittest.TestCase):
    def test_data_line_with_content_returns_text(self):
        line = 'data: {"choices":[{"delta":{"content":"Hi"}}]}'
        self.assertEqual(bench.parse_sse_line(line), "Hi")

    def test_done_marker_returns_none(self):
        self.assertIsNone(bench.parse_sse_line("data: [DONE]"))

    def test_blank_and_comment_lines_return_empty(self):
        self.assertEqual(bench.parse_sse_line(""), "")
        self.assertEqual(bench.parse_sse_line(": keep-alive"), "")

    def test_role_only_delta_returns_empty(self):
        self.assertEqual(bench.parse_sse_line('data: {"choices":[{"delta":{"role":"assistant"}}]}'), "")


class Summarise(unittest.TestCase):
    def test_summary_fields(self):
        runs = [
            {"start": 0.0, "first_token": 0.5, "end": 2.5, "tokens": 40},
            {"start": 0.0, "first_token": 1.5, "end": 3.5, "tokens": 40},
        ]
        s = bench.summarise(runs)
        self.assertEqual(s["requests"], 2)
        self.assertAlmostEqual(s["ttft_p50"], 1.0)
        self.assertAlmostEqual(s["latency_p50"], 3.0)
        # decode tokens per second = tokens / (end - first_token) = 40 / 2.0 = 20 for both
        self.assertAlmostEqual(s["tokens_per_second_p50"], 20.0)

    def test_cost_per_million_tokens(self):
        # 3.60 per hour, 1000 tokens per second -> 3.6M tokens per hour -> 1.00 per million
        self.assertAlmostEqual(bench.cost_per_million_tokens(3.60, 1000.0), 1.0)

    def test_cost_rejects_zero_throughput(self):
        with self.assertRaises(ValueError):
            bench.cost_per_million_tokens(3.60, 0.0)


class Capacity(unittest.TestCase):
    def test_kv_cache_bytes_per_token(self):
        # 2 (K and V) * layers * kv_heads * head_dim * bytes
        self.assertEqual(bench.kv_cache_bytes_per_token(layers=32, kv_heads=8, head_dim=128, dtype_bytes=2), 131072)

    def test_weights_gib(self):
        # 8e9 params at 2 bytes = 16e9 bytes = about 14.9 GiB
        self.assertAlmostEqual(bench.weights_gib(8e9, 2), 14.90, places=2)


if __name__ == "__main__":
    unittest.main()
