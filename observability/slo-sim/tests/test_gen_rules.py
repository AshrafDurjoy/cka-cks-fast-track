"""Tests for gen_rules.py (PrometheusRule generator) and sim.py (scenario report). Written before the code.
Status: run on the work Mac, YAML parse only; promtool is not installed here so the rules are not checked by Prometheus.

Run: python3 observability/slo-sim/tests/test_gen_rules.py   (needs PyYAML)
"""

import os
import subprocess
import sys
import unittest

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import gen_rules as gr  # noqa: E402
import sim  # noqa: E402

ERR = 'sum(rate(http_requests_total{job="web",code=~"5.."}[{w}]))'
TOT = 'sum(rate(http_requests_total{job="web"}[{w}]))'


def make(**kw):
    args = dict(name="demo_web", slo=0.995, period_days=28, errors=ERR, total=TOT, runbook="runbooks/demo-web.md")
    args.update(kw)
    return gr.generate(**args)


def rules_of(text):
    doc = yaml.safe_load(text)
    groups = {g["name"]: g["rules"] for g in doc["spec"]["groups"]}
    return doc, groups


class TestGenerate(unittest.TestCase):
    def test_valid_prometheusrule_shape(self):
        doc, groups = rules_of(make())
        self.assertEqual(doc["kind"], "PrometheusRule")
        self.assertEqual(doc["apiVersion"], "monitoring.coreos.com/v1")
        self.assertEqual(set(groups), {"slo-demo_web-recording", "slo-demo_web-alerts"})

    def test_one_recording_rule_per_distinct_window(self):
        _, groups = rules_of(make())
        recs = groups["slo-demo_web-recording"]
        self.assertEqual([r["record"] for r in recs],
                         [f"slo:demo_web_errors:ratio_rate{w}" for w in ("5m", "30m", "1h", "2h", "6h", "1d", "3d")])

    def test_recording_expr_is_errors_over_total_with_the_window_filled_in(self):
        _, groups = rules_of(make())
        r = [x for x in groups["slo-demo_web-recording"] if x["record"].endswith("ratio_rate6h")][0]
        self.assertIn('code=~"5.."}[6h]', r["expr"])
        self.assertIn('job="web"}[6h]', r["expr"])
        self.assertNotIn("{w}", r["expr"])

    def test_four_alerts_each_use_both_windows_and_the_budget(self):
        _, groups = rules_of(make())
        alerts = groups["slo-demo_web-alerts"]
        self.assertEqual(len(alerts), 4)
        want = [("1h", "5m", "14.4"), ("6h", "30m", "6"), ("1d", "2h", "3"), ("3d", "6h", "1")]
        for a, (lw, sw, burn) in zip(alerts, want):
            self.assertIn(f"ratio_rate{lw} > ({burn} * 0.005)", a["expr"])
            self.assertIn(f"ratio_rate{sw} > ({burn} * 0.005)", a["expr"])
            self.assertIn(" and ", a["expr"])
        self.assertEqual([a["labels"]["severity"] for a in alerts], ["page", "page", "ticket", "ticket"])

    def test_annotations_state_budget_share_for_the_period(self):
        _, groups = rules_of(make())
        a = groups["slo-demo_web-alerts"][0]
        self.assertIn("2%", a["annotations"]["summary"])        # 14.4 x 1h of 28 days is 14.4/672 = 2.14%, shown as about 2%
        self.assertEqual(a["annotations"]["runbook"], "runbooks/demo-web.md")

    def test_agrees_with_the_hand_written_demo_web_rule(self):
        with open(os.path.join(REPO, "observability", "rules", "slo-demo-web.yaml")) as f:
            existing = f.read()
        _, groups = rules_of(make())
        a = groups["slo-demo_web-alerts"]
        self.assertIn("14.4 * 0.005", existing)
        self.assertIn("14.4 * 0.005", a[0]["expr"])
        self.assertIn("6 * 0.005", existing)
        self.assertIn("6 * 0.005", a[1]["expr"])

    def test_999_slo_budget_is_written_cleanly(self):
        _, groups = rules_of(make(slo=0.999, period_days=30))
        self.assertIn("(14.4 * 0.001)", groups["slo-demo_web-alerts"][0]["expr"])

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            make(errors="sum(rate(x[5m]))")          # no {w} placeholder
        with self.assertRaises(ValueError):
            make(name="Bad Name")
        with self.assertRaises(ValueError):
            make(slo=1.0)
        with self.assertRaises(ValueError):
            make(period_days=0)

    def test_no_em_dash_and_no_tabs(self):
        t = make()
        self.assertNotIn("\u2014", t)
        self.assertNotIn("\t", t)

    def test_command_line_prints_the_same_text(self):
        out = subprocess.run([sys.executable, os.path.join(HERE, "gen_rules.py"), "--name", "demo_web", "--slo", "0.995", "--period-days", "28",
                              "--errors", ERR, "--total", TOT, "--runbook", "runbooks/demo-web.md"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), make().strip())


class TestPromtoolFile(unittest.TestCase):
    def test_conversion_keeps_the_groups_and_drops_the_wrapper(self):
        import to_promtool
        d = yaml.safe_load(to_promtool.convert(make()))
        self.assertEqual(list(d), ["groups"])
        self.assertEqual(len(d["groups"]), 2)

    def test_conversion_refuses_other_kinds(self):
        import to_promtool
        with self.assertRaises(ValueError):
            to_promtool.convert("kind: ConfigMap\n")


class TestSim(unittest.TestCase):
    def test_three_scenarios_exist(self):
        self.assertEqual(sorted(sim.SCENARIOS), ["blip", "leak", "outage"])

    def test_outage_report_shows_a_fast_page_and_a_late_naive_alert(self):
        text = sim.run("outage", 0.999, 30)
        self.assertIn("page", text)
        self.assertIn("30 day threshold alert", text)
        self.assertIn("budget spent when it fired", text)

    def test_leak_report_says_the_fast_tier_never_fires(self):
        text = sim.run("leak", 0.999, 30)
        self.assertIn("never fires", text)

    def test_unknown_scenario(self):
        with self.assertRaises(ValueError):
            sim.run("meteor", 0.999, 30)

    def test_report_has_no_em_dash(self):
        for s in sim.SCENARIOS:
            self.assertNotIn("\u2014", sim.run(s, 0.999, 30))


if __name__ == "__main__":
    unittest.main()
