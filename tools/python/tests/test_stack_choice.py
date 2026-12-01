"""Tests for the serving stack chooser. Written before stack_choice.py. Status: not run.

Run: python3 -m unittest tools.python.tests.test_stack_choice
"""

import time
import unittest

from tools.python import stack_choice as s


def w(**kw):
    base = dict(params_b=8, gpus_per_replica=1, replicas=2, traffic="steady", prefix_reuse=0.1,
                prompt_tokens=1000, ttft_ms=1000, team_size=2, hardware="nvidia", scale_to_zero=False)
    base.update(kw)
    return s.Workload(**base)


class Cases(unittest.TestCase):
    def test_small_steady_service_stays_simple(self):
        r = s.choose(w())
        self.assertEqual((r["engine"], r["stack"]), ("vllm", "deployment+gateway"))

    def test_bursty_internal_model_wanting_scale_to_zero_gets_kserve(self):
        r = s.choose(w(traffic="bursty", scale_to_zero=True))
        self.assertEqual(r["stack"], "kserve-serverless")
        self.assertTrue(any("cold start" in x for x in r["reasons"]))

    def test_agent_traffic_with_shared_prefix_picks_sglang_and_cache_aware_routing(self):
        r = s.choose(w(prefix_reuse=0.8, replicas=8, team_size=6))
        self.assertEqual(r["engine"], "sglang")
        self.assertEqual(r["stack"], "llm-d")

    def test_405b_across_nodes_needs_lws(self):
        r = s.choose(w(params_b=405, gpus_per_replica=16, replicas=4, team_size=8))
        self.assertIn("lws", r["extras"])

    def test_long_prompts_tight_ttft_at_scale_disaggregate(self):
        r = s.choose(w(prompt_tokens=8000, ttft_ms=300, replicas=16, team_size=10))
        self.assertIn(r["stack"], ("llm-d", "dynamo"))
        self.assertIn("disaggregated prefill and decode", r["extras"])

    def test_non_nvidia_never_gets_dynamo(self):
        r = s.choose(w(prompt_tokens=8000, ttft_ms=300, replicas=16, team_size=10, hardware="amd", prefer="dynamo"))
        self.assertNotEqual(r["stack"], "dynamo")
        self.assertEqual(r["engine"], "vllm")

    def test_tiny_team_warned_off_complex_stacks(self):
        r = s.choose(w(prefix_reuse=0.8, replicas=8, team_size=1))
        self.assertTrue(any("team" in x for x in r["reasons"]))


class Performance(unittest.TestCase):
    def test_10k_decisions_under_one_second(self):
        t = time.perf_counter()
        for i in range(10_000):
            s.choose(w(replicas=1 + i % 32, prefix_reuse=(i % 10) / 10, prompt_tokens=500 + i % 9000))
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
