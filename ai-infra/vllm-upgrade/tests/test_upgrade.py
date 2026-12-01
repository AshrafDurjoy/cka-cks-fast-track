"""Tests for the compatibility checker and the canary gate. Written before compat.py and gate.py.
Status: not run.

Run: python3 ai-infra/vllm-upgrade/tests/test_upgrade.py   (stdlib only; compat reads compat.json if PyYAML is missing)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import compat  # noqa: E402
import gate  # noqa: E402

T = compat.load()
OLD = {"requests": 1000, "p95_ms": 800, "eval_score": 82.0, "error_rate": 0.002}


def new(**kw):
    m = dict(OLD)
    m.update(kw)
    return m


class Compat(unittest.TestCase):
    def test_native_when_driver_new_enough(self):
        self.assertEqual(compat.check("vllm-0.33.0", 580, "hopper", T)["mode"], "native")

    def test_old_driver_on_datacentre_gpu_needs_forward_compat_package(self):
        r = compat.check("vllm-0.33.0", 550, "hopper", T)
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "forward")
        self.assertIn("cuda-compat-13-0", r["reasons"][0])

    def test_minor_version_compatibility_within_a_major(self):
        self.assertEqual(compat.check("vllm-0.6.4", 530, "hopper", T)["mode"], "minor-version")

    def test_gpu_newer_than_the_toolkit(self):
        r = compat.check("vllm-0.6.4", 600, "blackwell", T)
        self.assertFalse(r["ok"])
        self.assertIn("needs CUDA 12.8", r["reasons"][0])

    def test_unknown_engine_blocks(self):
        self.assertFalse(compat.check("vllm-9.9", 600, "hopper", T)["ok"])

    def test_json_copy_matches_yaml(self):
        import json
        with open(os.path.join(HERE, "compat.json")) as f:
            self.assertEqual(json.load(f), T)


class Gate(unittest.TestCase):
    def test_promote_within_limits(self):
        self.assertEqual(gate.judge(OLD, new(p95_ms=850))["verdict"], "promote")

    def test_each_rule_rolls_back(self):
        for bad in (dict(p95_ms=900), dict(eval_score=80.5), dict(error_rate=0.02)):
            self.assertEqual(gate.judge(OLD, new(**bad))["verdict"], "rollback", bad)

    def test_too_few_requests_holds(self):
        self.assertEqual(gate.judge(OLD, new(requests=50))["verdict"], "hold")

    def test_rollout_stops_at_first_bad_step(self):
        r = gate.rollout(OLD, {5: new(), 25: new(), 50: new(error_rate=0.05), 100: new()})
        self.assertEqual((r["final"], r["at"]), ("rollback", 50))

    def test_rollout_promotes_all_the_way(self):
        r = gate.rollout(OLD, {s: new() for s in gate.STEPS})
        self.assertEqual(r["final"], "promoted")


class Performance(unittest.TestCase):
    def test_10k_checks_and_judgements_under_one_second(self):
        t = time.perf_counter()
        for i in range(10_000):
            compat.check("vllm-0.33.0", 500 + i % 100, ("ampere", "hopper", "blackwell")[i % 3], T)
            gate.judge(OLD, new(p95_ms=700 + i % 200))
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
