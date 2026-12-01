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
                    yield name, g["name"], r

    def test_at_least_two_rule_files(self):
        self.assertGreaterEqual(len(self.docs), 2)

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
