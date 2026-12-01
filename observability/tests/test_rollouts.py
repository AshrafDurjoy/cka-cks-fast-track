"""Tests for the canary Rollout and its AnalysisTemplate. Written before the manifests. Status: not run."""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rollouts")


def load(name):
    with open(os.path.join(DIR, name)) as f:
        return yaml.safe_load(f)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Canary(unittest.TestCase):
    def test_rollout_uses_canary_steps_with_analysis(self):
        r = load("demo-web-rollout.yaml")
        self.assertEqual(r["kind"], "Rollout")
        steps = r["spec"]["strategy"]["canary"]["steps"]
        weights = [s["setWeight"] for s in steps if "setWeight" in s]
        self.assertEqual(weights, sorted(weights))
        self.assertLess(weights[0], 50)
        self.assertTrue(any("analysis" in s for s in steps) or "analysis" in r["spec"]["strategy"]["canary"])

    def test_image_is_pinned(self):
        r = load("demo-web-rollout.yaml")
        image = r["spec"]["template"]["spec"]["containers"][0]["image"]
        self.assertRegex(image, r":[0-9][\w.-]*$")

    def test_analysis_fails_on_error_ratio(self):
        a = load("analysis-error-ratio.yaml")
        self.assertEqual(a["kind"], "AnalysisTemplate")
        m = a["spec"]["metrics"][0]
        self.assertIn("prometheus", m["provider"])
        self.assertIn("<", m["successCondition"])
        self.assertGreaterEqual(m["failureLimit"], 0)


if __name__ == "__main__":
    unittest.main()
