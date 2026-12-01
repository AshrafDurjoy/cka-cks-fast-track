"""Tests for observability/rules/*.yaml. Written before the rules. Status: not run.

Run: python3 -m unittest discover -s observability/tests -t .
Needs PyYAML (pip install pyyaml); the tests skip without it.
"""

import glob
import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

RULES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules")


def load_rules():
    docs = []
    for path in sorted(glob.glob(os.path.join(RULES_DIR, "*.yaml"))):
        with open(path) as f:
            for d in yaml.safe_load_all(f):
                if d:
                    docs.append((os.path.basename(path), d))
    return docs


@unittest.skipUnless(yaml, "PyYAML not installed")
class PrometheusRules(unittest.TestCase):
    def setUp(self):
        self.docs = load_rules()

    def alerts(self):
        for name, d in self.docs:
            for g in d["spec"]["groups"]:
                for r in g["rules"]:
                    if "alert" in r:
                        yield name, g["name"], r

    def records(self):
        for name, d in self.docs:
            for g in d["spec"]["groups"]:
                for r in g["rules"]:
                    if "record" in r:
                        yield name, r

    def test_every_rule_is_an_alert_or_a_recording(self):
        for name, d in self.docs:
            for g in d["spec"]["groups"]:
                for r in g["rules"]:
                    with self.subTest(file=name, rule=r.get("alert") or r.get("record")):
                        self.assertTrue(("alert" in r) != ("record" in r))
                        self.assertTrue(r.get("expr", "").strip())

    def test_recording_rule_names_follow_level_metric_operation(self):
        for name, r in self.records():
            self.assertRegex(r["record"], r"^[a-z_]+:[a-z_]+:[a-z0-9_]+$", r["record"])

    def test_slo_burn_rate_alerts_use_both_windows(self):
        rules = {r["alert"]: r for _, _, r in self.alerts()}
        fast, slow = rules["DemoWebErrorBudgetFastBurn"], rules["DemoWebErrorBudgetSlowBurn"]
        self.assertIn("14.4", fast["expr"])
        self.assertIn("rate1h", fast["expr"])
        self.assertIn("rate5m", fast["expr"])
        self.assertEqual(fast["labels"]["severity"], "page")
        self.assertIn("6", slow["expr"])
        self.assertIn("rate6h", slow["expr"])
        self.assertIn("rate30m", slow["expr"])
        self.assertEqual(slow["labels"]["severity"], "warning")

    def test_every_recorded_window_is_defined(self):
        recorded = {r["record"] for _, r in self.records()}
        for window in ("rate5m", "rate30m", "rate1h", "rate6h"):
            self.assertIn(f"sli:demo_web_errors:{window}", recorded)

    def test_at_least_two_rule_files(self):
        self.assertGreaterEqual(len(self.docs), 3)

    def test_every_doc_is_a_prometheusrule_in_monitoring(self):
        for name, d in self.docs:
            self.assertEqual(d["apiVersion"], "monitoring.coreos.com/v1", name)
            self.assertEqual(d["kind"], "PrometheusRule", name)
            self.assertEqual(d["metadata"]["namespace"], "monitoring", name)

    def test_every_alert_has_expr_for_severity_and_summary(self):
        for name, group, r in self.alerts():
            with self.subTest(file=name, alert=r.get("alert")):
                self.assertIn("alert", r)
                self.assertTrue(r.get("expr", "").strip())
                self.assertRegex(r.get("for", ""), r"^\d+[smh]$")
                self.assertIn(r["labels"]["severity"], {"info", "warning", "critical", "page"})
                self.assertTrue(r["annotations"]["summary"].strip())
                self.assertTrue(r["annotations"].get("runbook", "").strip(), "every alert links a runbook")

    def test_alert_names_are_unique(self):
        names = [r["alert"] for _, _, r in self.alerts()]
        self.assertEqual(len(names), len(set(names)))

    def test_pod_restart_alert_exists_and_uses_restart_counter(self):
        rules = {r["alert"]: r for _, _, r in self.alerts()}
        self.assertIn("PodRestartingOften", rules)
        self.assertIn("kube_pod_container_status_restarts_total", rules["PodRestartingOften"]["expr"])

    def test_gpu_idle_alert_uses_dcgm_utilisation(self):
        rules = {r["alert"]: r for _, _, r in self.alerts()}
        self.assertIn("GPUIdle", rules)
        self.assertIn("DCGM_FI_DEV_GPU_UTIL", rules["GPUIdle"]["expr"])


if __name__ == "__main__":
    unittest.main()
