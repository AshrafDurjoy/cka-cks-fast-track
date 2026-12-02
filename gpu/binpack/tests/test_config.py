"""Unit tests for scheduler-config.yaml. Written before the config. Status: not run.

Run: python3 gpu/binpack/tests/test_config.py   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(yaml, "PyYAML not installed")
class SchedulerConfig(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "scheduler-config.yaml")) as f:
            self.cfg = yaml.safe_load(f)

    def test_default_profile_kept(self):
        names = [p["schedulerName"] for p in self.cfg["profiles"]]
        self.assertIn("default-scheduler", names)
        self.assertIn("gpu-pack", names)

    def test_gpu_pack_uses_most_allocated_weighted_on_gpus(self):
        prof = [p for p in self.cfg["profiles"] if p["schedulerName"] == "gpu-pack"][0]
        fit = [c for c in prof["pluginConfig"] if c["name"] == "NodeResourcesFit"][0]
        strat = fit["args"]["scoringStrategy"]
        self.assertEqual(strat["type"], "MostAllocated")
        weights = {r["name"]: r["weight"] for r in strat["resources"]}
        self.assertGreater(weights["nvidia.com/gpu"], weights["cpu"])


if __name__ == "__main__":
    unittest.main()
