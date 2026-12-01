"""Tests for report.py and the Prometheus rules. Written before them. Status: not run.

Run: python3 finops/gpu-idle/tests/test_report.py   (rules test skips without PyYAML)
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import report  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

SAMPLES = os.path.join(HERE, "fake", "samples.json")


class Report(unittest.TestCase):
    def setUp(self):
        if not os.path.exists(SAMPLES):
            with open(SAMPLES, "w") as f:
                subprocess.run([sys.executable, os.path.join(HERE, "fake", "make_samples.py")], stdout=f, check=True)

    def test_plan_on_fake_samples(self):
        lines = []
        plan, calls = report.main([SAMPLES], out=lines.append)
        acts = {p["pod"]: p["action"] for p in plan}
        self.assertEqual(acts, {"nb-alice": "scale-to-zero", "train-llm": "page-owner",
                                "serve-embed": "report", "nb-keep": "skip (keep)"})
        self.assertEqual(calls, [])  # nothing without --apply-plan
        self.assertTrue(any(line.startswith("team research:") for line in lines))

    def test_apply_plan_prints_only_for_scale_to_zero(self):
        ran = []
        _, calls = report.main([SAMPLES, "--apply-plan", "--owner", "nb-alice"], runner=lambda *a, **k: ran.append(a),
                               out=lambda s: None)
        self.assertEqual(ran, [])
        self.assertEqual([c[5] for c in calls], ["annotate", "scale"])
        self.assertIn("--replicas=0", calls[1])
        self.assertTrue(all("nb-alice" in c for c in calls))

    def test_apply_runs_without_shell(self):
        ran = []
        report.main([SAMPLES, "--apply", "--owner", "nb-alice"], runner=lambda argv, **k: ran.append(k), out=lambda s: None)
        self.assertEqual(len(ran), 2)
        self.assertTrue(all("shell" not in k for k in ran))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Rules(unittest.TestCase):
    def test_rules_use_sm_activity_and_exported_labels(self):
        with open(os.path.join(HERE, "rules", "gpu-idle.yaml")) as f:
            doc = yaml.safe_load(f)
        rules = doc["spec"]["groups"][0]["rules"]
        exprs = " ".join(r["expr"] for r in rules)
        self.assertIn("DCGM_FI_PROF_SM_ACTIVE", exprs)
        self.assertNotIn("DCGM_FI_DEV_GPU_UTIL", exprs)
        idle_alert = [r for r in rules if r.get("alert") == "GPUIdleHour"][0]
        self.assertIn("exported_pod", idle_alert["expr"])
        self.assertIn("[1h]", idle_alert["expr"])


if __name__ == "__main__":
    unittest.main()
