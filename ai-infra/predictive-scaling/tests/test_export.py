"""Tests for export.py and demo.yaml. Written before both. Status: not run.

Run: python3 ai-infra/predictive-scaling/tests/test_export.py   (YAML tests skip without PyYAML)
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import export as e  # noqa: E402
import forecast as f  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


class Export(unittest.TestCase):
    PLAN = [1] * 9 + [10] * 3 + [1] * 12  # one spike 09:00 to 12:00

    def test_windows(self):
        self.assertEqual(e.windows(self.PLAN, baseline=1), [(9, 12, 10)])

    def test_trigger_starts_one_lead_early(self):
        (t,) = e.triggers(self.PLAN, baseline=1, lead_min=10)
        self.assertEqual(t["type"], "cron")
        self.assertEqual(t["metadata"]["start"], "50 8 * * *")
        self.assertEqual(t["metadata"]["end"], "0 12 * * *")
        self.assertEqual(t["metadata"]["desiredReplicas"], "10")  # KEDA wants a string

    def test_start_never_equals_end_and_midnight_wraps(self):
        plan = [5] + [1] * 23
        (t,) = e.triggers(plan, baseline=1, lead_min=15)
        self.assertEqual(t["metadata"]["start"], "45 23 * * *")
        self.assertNotEqual(t["metadata"]["start"], t["metadata"]["end"])

    def test_no_window_needed_at_baseline(self):
        self.assertEqual(e.triggers([1] * 24, baseline=1, lead_min=10), [])

    def test_forecast_plan_exports(self):
        demand = []
        for h in range(3 * 168):
            day, hour = divmod(h % 168, 24)
            demand.append(80 if day < 5 and 9 <= hour < 12 else 20)
        plan = f.plan_predictive(demand, 10, 1, 0.2)
        monday = plan[2 * 168: 2 * 168 + 24]
        trig = e.triggers(monday, baseline=min(monday), lead_min=10)
        self.assertEqual(len(trig), 1)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Demo(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "demo.yaml")) as fh:
            self.docs = {(d["kind"], d["metadata"]["name"]): d for d in yaml.safe_load_all(fh)}

    def test_cron_window_and_safety_trigger(self):
        so = self.docs[("ScaledObject", "server")]
        kinds = [t["type"] for t in so["spec"]["triggers"]]
        self.assertEqual(kinds, ["cron", "cpu"])
        cron = so["spec"]["triggers"][0]["metadata"]
        self.assertNotEqual(cron["start"], cron["end"])
        self.assertIsInstance(cron["desiredReplicas"], str)
        self.assertNotEqual(cron["desiredReplicas"], "0")

    def test_warm_pool_is_lowest_priority_and_never_preempts(self):
        pc = self.docs[("PriorityClass", "warm-pool")]
        self.assertLess(pc["value"], 0)
        self.assertEqual(pc["preemptionPolicy"], "Never")
        wp = self.docs[("Deployment", "warm-pool")]["spec"]["template"]["spec"]
        self.assertEqual(wp["priorityClassName"], "warm-pool")


if __name__ == "__main__":
    unittest.main()
