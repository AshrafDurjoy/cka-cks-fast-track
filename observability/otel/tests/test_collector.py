"""Unit tests for the Collector values. Written before collector-values.yaml. Status: not run.

Run: python3 observability/otel/tests/test_collector.py   (skips without PyYAML)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Collector(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "collector-values.yaml")) as f:
            self.v = yaml.safe_load(f)
        self.cfg = self.v["config"]
        self.pipes = self.cfg["service"]["pipelines"]

    def test_image_pinned(self):
        self.assertNotIn(self.v["image"]["tag"], ("latest", ""))

    def test_memory_limiter_first_batch_last(self):
        for name, p in self.pipes.items():
            self.assertEqual(p["processors"][0], "memory_limiter", name)
            self.assertEqual(p["processors"][-1], "batch", name)

    def test_every_processor_used_is_defined(self):
        for p in self.pipes.values():
            for proc in p["processors"]:
                self.assertIn(proc, self.cfg["processors"])

    def test_metrics_drop_ids_traces_keep_them(self):
        drops = {a["key"] for a in self.cfg["processors"]["attributes/drop-high-cardinality"]["actions"]
                 if a["action"] == "delete"}
        self.assertTrue({"user_id", "request_id"} <= drops)
        self.assertIn("attributes/drop-high-cardinality", self.pipes["metrics"]["processors"])
        self.assertNotIn("attributes/drop-high-cardinality", self.pipes["traces"]["processors"])

    def test_memory_limit_set(self):
        self.assertIn("memory", self.v["resources"]["limits"])


if __name__ == "__main__":
    unittest.main()
